#pragma bank 255
/* Travel uses 1/16-pixel precision. Lane is a
   screen-space perpendicular offset measured from the diagonal house curb. */
#include <gbdk/platform.h>
#include <gb/cgb.h>
#include <stdint.h>
#include <string.h>
#include "states/maple.h"
#include "actor.h"
#include "camera.h"
#include "input.h"
#include "fade_manager.h"
#include "palette.h"
#include "scroll.h"
#include "ui.h"
#include "vm.h"
#include "data_manager.h"
#include "data/scene_routesunset.h"
#include "data/scene_routeblue.h"
#include "maple_audio.h"
#include "maple_flags.h"
#include "maple_sprites.h"
#include "maple_targets.h"
#include "maple_ui.h"

enum route_phase { BRIEF, RIDING, PAUSED, COMPLETE, WIPED_OUT, RESTARTING, CHANGING_STREET };
enum roadside_kind { BIN, DOG, WALKER, BUNDLE, DRIVEWAY_DOG };
typedef struct { uint16_t x; int8_t lane; uint8_t kind; } roadside_t;
#define DRIVEWAY_X 322u
#define DOG_CROUCH_TICKS 32u
#define DOG_CROSS_TICKS 60u

/* Early objects teach steering one at a time. The final driveways alternate
   inside/outside hazards; no pair spans the width of the road. */
static const roadside_t maple_roadside[] = {
    {215,26,BIN}, {DRIVEWAY_X,-3,DRIVEWAY_DOG}, {454,25,BUNDLE}, {500,31,WALKER},
    {605,15,BIN}, {711,27,DOG}, {818,15,BUNDLE}, {918,33,WALKER}, {956,28,BIN}
};
static const roadside_t palms_roadside[] = {
    {179,35,WALKER}, {247,18,BIN}, {357,24,BUNDLE}, {403,32,DOG}, {482,16,WALKER},
    {568,35,BIN}, {661,25,DOG}, {738,20,BUNDLE}, {824,13,WALKER}, {917,34,BIN}, {991,24,DOG}
};
static const roadside_t blue_roadside[] = {
    {168,30,DOG}, {235,15,BIN}, {314,26,WALKER}, {373,20,BUNDLE}, {454,38,BIN},
    {522,23,DOG}, {608,20,WALKER}, {678,14,BIN}, {744,29,BUNDLE}, {809,31,DOG},
    {866,14,WALKER}, {963,38,BIN}, {1014,24,DOG}
};
#define COUNT(a) (sizeof(a) / sizeof((a)[0]))
#define ROUTE_END 992u
#define MAX_PAPERS 9u
#define FLIGHT_FRAMES 24u
#define BUFFER_FRAMES 5u
#define IMPACT_FRAMES 18u
#define SCORE_FRAMES 32u

uint16_t maple_distance_q4, maple_rider_x, maple_score;
uint8_t maple_phase, maple_lane, maple_papers, maple_lives;
uint8_t maple_delivered, maple_missed, maple_damage, maple_iframes, maple_paper_age;
uint8_t maple_route_index;

static const roadside_t *const roadside_lists[] = {maple_roadside, palms_roadside, blue_roadside};
static const uint8_t roadside_counts[] = {COUNT(maple_roadside), COUNT(palms_roadside), COUNT(blue_roadside)};
static const roadside_t *roadside;
static const maple_lot_t *lots;
static const maple_car_t *cars;
static uint8_t roadside_count, prior_deliveries;
static uint16_t entry_score;

BANKREF_EXTERN(maple_go_sunset)
BANKREF_EXTERN(maple_go_blue)
BANKREF_EXTERN(maple_go_title)
extern uint8_t maple_go_sunset[], maple_go_blue[], maple_go_title[];

static uint16_t travel, clock_ticks, spent_objects, paper_start_x, flash_x;
static int8_t paper_start_lane, flash_lane;
static uint8_t throw_speed, throw_pending;
static uint8_t served_mask, missed_mask, passed_lot, speed_q4;
static uint8_t message, message_ticks, flash_pose, flash_ticks, flash_length, hud_dirty, block_number;
static uint8_t last_buttons, end_delay, first_visible, past_visible;
static uint8_t driveway_ticks, flag_ticks;
static const maple_flag_t *dropping_flag;
static const uint8_t throw_arc[] = {
    30,31,32,33,34,34,33,32,31,30,29,27,25,23,22,20,18,16,14,12,10,8,5,2,0
};

static const uint8_t flight_reach[] = {
    0, 1, 3, 5, 7, 8, 10, 12, 14, 16, 17, 19, 21, 23, 25, 26, 28, 30, 32, 34, 35, 37, 39, 41, 43
};
static const uint8_t flight_drift[3][25] = {
    {6,6,7,7,8,8,8,9,9,10,10,11,11,11,12,12,13,13,14,14,14,15,15,16,16},
    {6,6,6,7,7,7,7,7,8,8,8,8,9,9,9,9,9,10,10,10,10,10,11,11,11},
    {6,6,6,6,6,6,6,6,6,6,6,6,7,7,7,7,7,7,7,7,7,7,7,7,7},
};
static const uint8_t paper_spin[] = {MAPLE_PAPER_0, MAPLE_PAPER_END, MAPLE_PAPER_1, MAPLE_PAPER_EDGE};

static uint8_t near_x(uint16_t x, uint16_t target, uint8_t radius) {
    return x + radius >= target && x <= target + radius;
}
static uint8_t near_lane(int8_t lane, int8_t target, uint8_t radius) {
    return lane >= target - (int8_t)radius && lane <= target + (int8_t)radius;
}
static uint8_t driveway_progress(void) {
    return driveway_ticks > DOG_CROUCH_TICKS ? driveway_ticks - DOG_CROUCH_TICKS : 0u;
}
static uint16_t object_x(const roadside_t *o) {
    return o->kind == DRIVEWAY_DOG ? o->x + (driveway_progress() >> 2) : o->x;
}
static void tick_driveway_dog(void) {
    if (!driveway_ticks) {
        /* A fast rider sees the crouch farther back. Once it starts, the
           dog runs on its own clock, so braking can let it pass. */
        if (maple_rider_x + 3u * speed_q4 + 2u >= DRIVEWAY_X) driveway_ticks = 1;
    } else if (driveway_ticks < DOG_CROUCH_TICKS + DOG_CROSS_TICKS) {
        driveway_ticks++;
    }
}
static uint8_t driveway_pose(void) {
    if (!driveway_ticks || driveway_ticks == DOG_CROUCH_TICKS + DOG_CROSS_TICKS) return MAPLE_DOG_ALERT;
    if (driveway_ticks <= DOG_CROUCH_TICKS) return MAPLE_DOG_CROUCH;
    return ((driveway_ticks - DOG_CROUCH_TICKS - 1u) & 4u) ? MAPLE_DOG_STRIDE : MAPLE_DOG_BOUND;
}
static void camera_position(void) {
    travel = maple_distance_q4 >> 4;
    maple_rider_x = travel + 72u + (maple_lane >> 1);
    while (first_visible < roadside_count && object_x(&roadside[first_visible]) + 18u < travel) first_visible++;
    while (past_visible < roadside_count && roadside[past_visible].x <= travel + 177u) past_visible++;
    camera_settings = CAMERA_UNLOCKED;
    camera_x = PX_TO_SUBPX(travel + 80u);
    camera_y = PX_TO_SUBPX(568u - (travel >> 1));
}
static int16_t screen_y(uint16_t wx, int8_t lane) {
    return (int16_t)(130u + (travel >> 1)) - (int16_t)(wx >> 1) + lane;
}
static void inform(uint8_t msg) {
    message = msg;
    message_ticks = 64;
    hud_dirty = 1;
}
static void deduct(uint8_t cost) {
    maple_score = maple_score < cost ? 0u : maple_score - cost;
}
static void flash(uint16_t x, int8_t lane, uint8_t pose, uint8_t duration) {
    /* A simultaneous refill or crash has its own HUD notice and sound.
       Leave the earned points visible above the house. */
    if (flash_ticks && flash_length == SCORE_FRAMES && (pose == MAPLE_SUCCESS || pose == MAPLE_HIT)) return;
    flash_x = x; flash_lane = lane; flash_pose = pose;
    flash_ticks = flash_length = duration;
}
static void hud(void) {
    maple_ui_hud(maple_score, maple_papers, maple_lives, maple_delivered, message, block_number);
    hud_dirty = 0;
}
static void lower_flag(uint8_t lot) {
    dropping_flag = &maple_flags[lot];
    /* Successful throws land well inside the streamed viewport. The camera
       only advances, so these four map cells stay here until the box exits. */
    VBK_REG = VBK_BANK_1;
    set_bkg_tiles(dropping_flag->x,dropping_flag->y,2,2,dropping_flag->attrs);
    VBK_REG = VBK_BANK_0;
    set_bkg_tiles(dropping_flag->x,dropping_flag->y,2,2,dropping_flag->tilt);
    flag_ticks = 8;
}
static void settle_flag(void) {
    set_bkg_tiles(dropping_flag->x,dropping_flag->y,2,2,dropping_flag->down);
    flag_ticks = 0;
}
static void reset_route(void) {
    maple_distance_q4 = clock_ticks = spent_objects = 0;
    maple_score = entry_score;
    first_visible = past_visible = 0;
    served_mask = missed_mask = passed_lot = maple_delivered = maple_missed = maple_damage = 0;
    maple_iframes = maple_paper_age = throw_pending = message_ticks = flash_ticks = end_delay = 0;
    driveway_ticks = flag_ticks = 0;
    maple_lane = 26; speed_q4 = 10; maple_lives = 3; maple_papers = 5;
    message = MAPLE_MSG_NONE; block_number = hud_dirty = 1;
    camera_position();
}
void maple_init(void) BANKED {
    if (current_scene.bank == BANK(scene_routesunset) && current_scene.ptr == &scene_routesunset) {
        maple_route_index = 1;
    } else if (current_scene.bank == BANK(scene_routeblue) && current_scene.ptr == &scene_routeblue) {
        maple_route_index = 2;
    } else {
        maple_route_index = 0;
        entry_score = prior_deliveries = 0;
    }
    roadside = roadside_lists[maple_route_index];
    roadside_count = roadside_counts[maple_route_index];
    lots = route_lots[maple_route_index];
    cars = route_cars[maple_route_index];
    reset_route();
    maple_phase = BRIEF;
    last_buttons = joy;
    PLAYER.flags |= ACTOR_FLAG_HIDDEN;
    VBK_REG = 0;
    set_sprite_data(0, MAPLE_TILE_COUNT, maple_tile_data);
    if (maple_route_index == 0) {
        VBK_REG = VBK_BANK_1;
        set_bkg_data(MAPLE_FLAG_FIRST,MAPLE_FLAG_TILES,maple_flag_tiles);
        VBK_REG = VBK_BANK_0;
    }
    memcpy(SprPalette, maple_obj_colors, sizeof(maple_obj_colors));
    set_sprite_palette(0, MAPLE_OBJ_PALETTES, maple_obj_colors);
    maple_ui_init();
    maple_ui_brief();
}
static void begin_ride(void) {
    maple_phase = RIDING;
    maple_audio_begin();
    hud();
}
static void advance_route(void) {
    maple_audio_stop();
    fade_setspeed(0);
    fade_out_modal();
    ui_set_pos(0, MENU_CLOSED_Y);
    maple_phase = CHANGING_STREET;
    entry_score = maple_score;
    prior_deliveries += maple_delivered;
    if (maple_route_index == 0) {
        script_execute(BANK(maple_go_sunset), maple_go_sunset, 0, 0);
    } else if (maple_route_index == 1) {
        script_execute(BANK(maple_go_blue), maple_go_blue, 0, 0);
    } else {
        script_execute(BANK(maple_go_title), maple_go_title, 0, 0);
    }
}
/* Moving from the last block to the depot replaces the whole hardware
   tilemap. Keep the palette faded while tile data and the new OAM page settle. */
static void restart_at_depot(void) {
    maple_audio_stop();
    fade_setspeed(0);
    fade_out_modal();
    reset_route();
    scroll_repaint();
    hud();
    maple_phase = RESTARTING;
}
static void missed_lot(uint8_t index) {
    uint8_t mask = (uint8_t)(1u << index);
    if (lots[index].subscriber && !((served_mask | missed_mask) & mask)) {
        missed_mask |= mask; maple_missed++;
        deduct(25); inform(MAPLE_MSG_MISS); maple_audio_fx(MAPLE_FX_MISS);
    }
}
static void finish_route(uint8_t failed) {
    uint8_t i;
    if (flag_ticks) settle_flag();
    if (!failed) {
        for (i = passed_lot; i < COUNT(route_lots[0]); i++) missed_lot(i);
    }
    maple_phase = failed ? WIPED_OUT : COMPLETE;
    maple_paper_age = throw_pending = 0;
    flash_ticks = 0;
    end_delay = 22;
    maple_audio_fx(failed ? MAPLE_FX_OVER : MAPLE_FX_FINISH);
    maple_ui_end(failed, maple_score, maple_delivered, maple_missed, maple_damage, maple_lives,
                 prior_deliveries + maple_delivered);
}
static void throw_paper(void) {
    if (!maple_papers) {
        inform(MAPLE_MSG_EMPTY); maple_audio_fx(MAPLE_FX_MISS); return;
    }
    maple_papers--; hud_dirty = 1;
    paper_start_x = maple_rider_x - 3;
    paper_start_lane = (int8_t)maple_lane;
    /* A faster bicycle carries the folded paper farther along the street. */
    throw_speed = speed_q4 >= 15 ? 2 : (speed_q4 <= 7 ? 0 : 1);
    maple_paper_age = 1;
    maple_audio_fx(MAPLE_FX_THROW);
}
static uint16_t paper_x(uint8_t frame) {
    return paper_start_x - flight_drift[throw_speed][frame];
}
static int8_t paper_lane(uint8_t frame) {
    return paper_start_lane - flight_reach[frame];
}
static uint8_t aim_hint(const maple_lot_t *lot, uint16_t x, int8_t lane,
                        uint8_t box_x, uint8_t porch_x) {
    if (box_x || porch_x) {
        int8_t target = box_x ? lot->box_lane : lot->porch_lane;
        return lane > target ? MAPLE_MSG_CLOSER : MAPLE_MSG_WIDER;
    }
    if (near_lane(lane,lot->box_lane,7)) {
        return x < lot->box_x ? MAPLE_MSG_LATER : MAPLE_MSG_EARLIER;
    }
    if (near_lane(lane,lot->porch_lane,8)) {
        return x < lot->porch_x ? MAPLE_MSG_LATER : MAPLE_MSG_EARLIER;
    }
    return MAPLE_MSG_LANDED;
}
static void resolve_paper(void) {
    uint16_t x = paper_x(FLIGHT_FRAMES);
    int8_t lane = paper_lane(FLIGHT_FRAMES);
    uint8_t i, hint = MAPLE_MSG_LANDED;
    maple_paper_age = 0;
    for (i = 0; i < COUNT(route_lots[0]); ++i) {
        const maple_lot_t *l = &lots[i];
        uint8_t box_x, porch_x, box, mask;
        /* Lots are 128 pixels apart. Only the lot near the landing can
           supply a timing or steering hint. */
        if (x + 32u < l->porch_x) break;
        if (x > l->box_x + 32u) continue;
        box_x = near_x(x,l->box_x,10);
        porch_x = near_x(x,l->porch_x,13);
        box = box_x && near_lane(lane,l->box_lane,7);
        mask = (uint8_t)(1u << i);
        if (!box && !(porch_x && near_lane(lane,l->porch_lane,8))) {
            if (l->subscriber && !((served_mask | missed_mask) & mask)) {
                hint = aim_hint(l,x,lane,box_x,porch_x);
            }
            break;
        }
        if (!l->subscriber) {
            maple_damage++; deduct(75); inform(MAPLE_MSG_DAMAGE);
            maple_audio_fx(MAPLE_FX_DAMAGE);
            flash(x,lane,MAPLE_DAMAGE_POINTS,SCORE_FRAMES);
            return;
        }
        if ((served_mask | missed_mask) & mask) {
            if (served_mask & mask) hint = MAPLE_MSG_SERVED;
            break;
        }
        served_mask |= mask;
        if (maple_route_index == 0) lower_flag(i);
        maple_delivered++;
        maple_score += box ? 150 : 100;
        inform(box ? MAPLE_MSG_BOX : MAPLE_MSG_PORCH);
        if (box) {
            maple_audio_fx(MAPLE_FX_DELIVER);
            flash(l->box_x,l->box_lane,MAPLE_BOX_POINTS,SCORE_FRAMES);
        } else {
            maple_audio_fx(MAPLE_FX_PORCH);
            flash(l->porch_x,l->porch_lane,MAPLE_PORCH_POINTS,SCORE_FRAMES);
        }
        return;
    }
    /* Only passing an unserved subscriber costs points. */
    inform(hint);
    maple_audio_fx(MAPLE_FX_LAND);
    flash(x,lane,MAPLE_LANDED,IMPACT_FRAMES);
}
static int8_t object_lane(uint8_t index) {
    const roadside_t *o = &roadside[index];
    uint8_t t;
    if (o->kind == DRIVEWAY_DOG) return o->lane + (int8_t)driveway_progress();
    if (o->kind == DOG) {
        t = ((clock_ticks >> 1) + (uint8_t)o->x) & 63u;
        return (int8_t)o->lane - 14 + (t < 32u ? t : 63u - t);
    }
    if (o->kind == WALKER) {
        t = ((clock_ticks >> 2) + (uint8_t)o->x) & 63u;
        return (int8_t)o->lane - 19 + (t < 32u ? t : 63u - t);
    }
    return o->lane;
}
static void crash(uint16_t bit) {
    if (maple_iframes || (spent_objects & bit)) return;
    spent_objects |= bit;
    maple_lives--; maple_iframes = 76;
    deduct(50); inform(MAPLE_MSG_CRASH); maple_audio_fx(MAPLE_FX_CRASH);
    throw_pending = 0;
    flash(maple_rider_x,maple_lane-26,MAPLE_HIT,IMPACT_FRAMES);
    if (!maple_lives) finish_route(1);
}
static void check_roadside(void) {
    uint8_t i;
    for (i = first_visible; i < past_visible; ++i) {
        const roadside_t *o = &roadside[i];
        uint16_t bit;
        uint8_t pickup = o->kind == BUNDLE;
        if (!near_x(maple_rider_x, object_x(o), pickup ? 10 : 7)) continue;
        bit = 1u << i;
        if (spent_objects & bit) continue;
        if (!near_lane((int8_t)maple_lane,object_lane(i),pickup ? 7 : 4)) continue;
        if (pickup) {
            spent_objects |= bit;
            maple_papers = maple_papers > MAX_PAPERS-4 ? MAX_PAPERS : maple_papers+4;
            inform(MAPLE_MSG_REFILL); maple_audio_fx(MAPLE_FX_BUNDLE);
            flash(o->x,object_lane(i)-6,MAPLE_SUCCESS,IMPACT_FRAMES);
        } else crash(bit);
        if (maple_phase != RIDING) return;
    }
    for (i = 0; i < COUNT(route_cars[0]); ++i) {
        const maple_car_t *c = &cars[i];
        if (near_x(maple_rider_x,c->x,c->radius_x) && near_lane((int8_t)maple_lane,c->lane,c->radius_lane)) {
            crash(1u << (roadside_count + i));
        }
    }
}
static void tick_ride(uint8_t pressed) {
    uint8_t target_speed = 10, next_block;
    if (pressed & J_START) {
        throw_pending = 0;
        maple_phase = PAUSED;
        maple_audio_stop(); maple_ui_pause(); return;
    }
    if (joy & (J_B | J_DOWN)) target_speed = 6;
    else if (joy & J_UP) target_speed = 18;
    if (maple_iframes > 55) target_speed = 6;
    if (speed_q4 < target_speed) speed_q4++;
    else if (speed_q4 > target_speed) speed_q4--;
    if ((joy & J_LEFT) && maple_lane > 8) maple_lane--;
    else if ((joy & J_RIGHT) && maple_lane < 49) maple_lane++;
    if (maple_iframes) maple_iframes--;
    if (flash_ticks) flash_ticks--;
    if (message_ticks && !--message_ticks) { message = MAPLE_MSG_NONE; hud_dirty = 1; }

    maple_distance_q4 += speed_q4;
    if (maple_distance_q4 >= ROUTE_END*16u) maple_distance_q4 = ROUTE_END*16u;
    camera_position();
    if (maple_route_index == 0) tick_driveway_dog();
    if (flag_ticks && !--flag_ticks) settle_flag();
    if (maple_paper_age && ++maple_paper_age > FLIGHT_FRAMES) resolve_paper();
    if (travel < ROUTE_END) {
        if (!maple_paper_age && ((pressed & J_A) || throw_pending)) {
            throw_pending = 0;
            throw_paper();
        } else if ((pressed & J_A) && maple_papers && maple_paper_age > FLIGHT_FRAMES-BUFFER_FRAMES) {
            throw_pending = 1;
        }
    }
    check_roadside();
    if (maple_phase != RIDING) return;

    while (passed_lot < COUNT(route_lots[0]) && maple_rider_x > lots[passed_lot].box_x + 55) {
        missed_lot(passed_lot); passed_lot++;
    }
    next_block = passed_lot < 8 ? passed_lot+1 : 8;
    if (block_number != next_block) { block_number = next_block; hud_dirty = 1; }
    if (travel == ROUTE_END && !maple_paper_age) { finish_route(0); return; }
    if (hud_dirty) hud();
    maple_audio_tick(speed_q4 < 8 ? 0 : (speed_q4 > 14 ? 2 : 1));
    clock_ticks++;
}
void maple_update(void) BANKED {
    uint8_t pressed = joy & (uint8_t)~last_buttons;
    last_buttons = joy;
    if (maple_phase == RIDING) { tick_ride(pressed); return; }
    if (maple_phase == BRIEF) {
        if (pressed & (J_A | J_START)) begin_ride();
    } else if (maple_phase == PAUSED) {
        if (pressed & J_START) {
            maple_phase = RIDING; maple_audio_begin(); hud();
        }
    } else if (maple_phase == RESTARTING) {
        fade_in_modal();
        maple_audio_begin();
        maple_phase = RIDING;
    } else if (maple_phase == WIPED_OUT || maple_phase == COMPLETE) {
        maple_audio_tick(1);
        if (end_delay) end_delay--;
        else if (pressed & (J_A | J_START)) {
            if (maple_phase == WIPED_OUT) restart_at_depot();
            else advance_route();
        }
    }
}
static void draw_pose(uint8_t pose, uint16_t wx, int8_t lane, uint8_t height) {
    int16_t x = (int16_t)wx - (int16_t)travel;
    int16_t y;
    const maple_piece_t *piece;
    volatile OAM_item_t *oam;
    uint8_t n;
    if (x < -18 || x > 177) return;
    y = screen_y(wx,lane) - height;
    piece = maple_images[pose].pieces;
    n = maple_images[pose].count;
    oam = (volatile OAM_item_t *)((uint16_t)__render_shadow_OAM << 8) + allocated_hardware_sprites;
    while (n--) {
        int16_t px = x + piece->dx, py = y + piece->dy;
        if (px > -8 && px < 160 && py > -16 && py < 144 && allocated_hardware_sprites < 40) {
            oam->x = (uint8_t)(px+8); oam->y = (uint8_t)(py+16);
            oam->tile = piece->tile; oam->prop = piece->attr;
            oam++; allocated_hardware_sprites++;
        }
        piece++;
    }
}
void maple_render(void) BANKED {
    uint8_t i;
    uint8_t rider = (travel & 4) ? MAPLE_RIDER_0 : MAPLE_RIDER_1;
    if (maple_paper_age && maple_paper_age <= 10u) {
        rider = maple_paper_age <= 5u ? MAPLE_RELEASE : MAPLE_FOLLOW;
    }
    draw_pose(rider,maple_rider_x,(int8_t)maple_lane,0);
    if (maple_paper_age) {
        uint8_t f = maple_paper_age-1;
        draw_pose(paper_spin[(f >> 2) & 3u],paper_x(f),paper_lane(f),throw_arc[f]);
    }
    for (i=first_visible; i<past_visible; i++) {
        const roadside_t *o = &roadside[i];
        uint8_t pose;
        if (o->kind == BUNDLE) {
            if (spent_objects & (1u << i)) continue;
            pose = MAPLE_REFILL;
        } else if (o->kind == DRIVEWAY_DOG) pose = driveway_pose();
        else if (o->kind == DOG) pose = (clock_ticks & 8) ? MAPLE_DOG_0 : MAPLE_DOG_1;
        else if (o->kind == WALKER) pose = (clock_ticks & 16) ? MAPLE_WALKER_0 : MAPLE_WALKER_1;
        else pose = MAPLE_BIN;
        draw_pose(pose,object_x(o),object_lane(i),0);
    }
    if (flash_ticks) {
        uint8_t age = flash_length - flash_ticks;
        if (flash_pose == MAPLE_LANDED) {
            uint8_t bouncing = age < 5u;
            draw_pose(bouncing ? MAPLE_LAND_BOUNCE : MAPLE_LANDED,flash_x,flash_lane,bouncing);
        } else {
            draw_pose(flash_pose,flash_x,flash_lane,10u + (age >> 2));
        }
    }
}
