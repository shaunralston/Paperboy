#pragma bank 255

#include <gb/cgb.h>
#include <string.h>

#include "maple_ui.h"
#include "states/maple.h"
#include "palette.h"
#include "ui.h"

#define WIDTH 20u
#define MAX_ROWS 10u
#define FIRST_TILE 0xC0u
#define ATTR_FONT 0x0Fu  /* background palette 7, VRAM bank 1 */
extern UBYTE overlay_cut_scanline;

/* One 5x7 face for the display. Every letter is drawn on a whole native
   pixel. Special signs use the same baseline with their own printed ink. */
#define DOTS(v) ((v) << 1)
#define WHITE(v) DOTS(v), DOTS(v)
#define GOLD(v) DOTS(v), 0
#define RED(v) 0, DOTS(v)
#define GLYPH(a,b,c,d,e,f,g) 0,0,WHITE(a),WHITE(b),WHITE(c),WHITE(d),WHITE(e),WHITE(f),WHITE(g)
#define ICON_1(a,b,c,d,e,f,g) 0,0,GOLD(a),GOLD(b),GOLD(c),GOLD(d),GOLD(e),GOLD(f),GOLD(g)
#define ICON_2(a,b,c,d,e,f,g) 0,0,RED(a),RED(b),RED(c),RED(d),RED(e),RED(f),RED(g)
static const uint8_t type_tiles[] = {
    GLYPH(0,0,0,0,0,0,0),           /* space */
    GLYPH(14,17,17,31,17,17,17),     /* A */
    GLYPH(30,17,17,30,17,17,30),
    GLYPH(14,17,16,16,16,17,14),
    GLYPH(28,18,17,17,17,18,28),
    GLYPH(31,16,16,30,16,16,31),
    GLYPH(31,16,16,30,16,16,16),
    GLYPH(14,17,16,23,17,17,15),
    GLYPH(17,17,17,31,17,17,17),
    GLYPH(14,4,4,4,4,4,14),
    GLYPH(7,2,2,2,2,18,12),
    GLYPH(17,18,20,24,20,18,17),
    GLYPH(16,16,16,16,16,16,31),
    GLYPH(17,27,21,21,17,17,17),
    GLYPH(17,25,21,21,19,17,17),
    GLYPH(14,17,17,17,17,17,14),
    GLYPH(30,17,17,30,16,16,16),
    GLYPH(14,17,17,17,21,18,13),
    GLYPH(30,17,17,30,20,18,17),
    GLYPH(15,16,16,14,1,1,30),
    GLYPH(31,4,4,4,4,4,4),
    GLYPH(17,17,17,17,17,17,14),
    GLYPH(17,17,17,17,17,10,4),
    GLYPH(17,17,17,21,21,27,17),
    GLYPH(17,17,10,4,10,17,17),
    GLYPH(17,17,10,4,4,4,4),
    GLYPH(31,1,2,4,8,16,31),         /* Z */
    GLYPH(14,17,19,21,25,17,14),     /* 0 */
    GLYPH(4,12,4,4,4,4,14),
    GLYPH(14,17,1,2,4,8,31),
    GLYPH(30,1,1,14,1,1,30),
    GLYPH(2,6,10,18,31,2,2),
    GLYPH(31,16,16,30,1,1,30),
    GLYPH(14,16,16,30,17,17,14),
    GLYPH(31,1,2,4,4,8,8),
    GLYPH(14,17,17,14,17,17,14),
    GLYPH(14,17,17,15,1,1,14),
    GLYPH(0,0,0,0,0,0,4),            /* . */
    GLYPH(0,0,4,0,0,4,0),            /* : */
    GLYPH(1,1,2,4,8,16,16),          /* / */
    GLYPH(0,0,0,14,0,0,0),           /* - */
    GLYPH(0,0,4,14,4,0,0),           /* + */
    ICON_2(0,10,31,31,14,4,0),        /* % heart */
    GLYPH(0,7,13,27,23,30,0),        /* @ rolled paper */
    ICON_1(4,4,31,14,14,17,0),       /* * score */
    ICON_1(0,4,8,31,8,4,0),          /* < left */
    ICON_1(0,4,2,31,2,4,0),          /* > right */
    ICON_1(0,4,14,21,4,4,0),         /* ^ up */
    ICON_1(0,4,4,21,14,4,0),         /* ~ down */
    ICON_1(0,0,0,31,0,0,0),          /* = divider */
    ICON_2(0,30,30,16,16,16,0),      /* ! mailbox flag */
    ICON_1(0,14,31,21,31,14,0),      /* # paper bundle */
    ICON_1(0,10,21,17,10,4,0)        /* & empty heart */
};

static const palette_entry_t paper_inks = {
    CGB_COLOR(4,5,7), CGB_COLOR(28,21,12), CGB_COLOR(31,13,8), CGB_COLOR(31,29,23)
};

static uint8_t line_tiles[WIDTH];
static uint8_t hud_valid, last_papers, last_lives, last_delivered, last_message, last_block;
static uint16_t last_score;
static const char *const route_titles[] = {
    "= MAPLE MORNING ====", "= SUNSET PALMS =====", "= BLUE HOUR ========"
};
static const char *const route_names[] = {" MAPLE MORNING", " SUNSET PALMS", " BLUE HOUR"};
static const char *const route_lots[] = {"MAPLE   LOT", "PALMS   LOT", "BLUE    LOT"};

static uint8_t character(char c) {
    if (c >= 'A' && c <= 'Z') return FIRST_TILE + 1 + c - 'A';
    if (c >= '0' && c <= '9') return FIRST_TILE + 27 + c - '0';
    switch (c) {
        case '.': return FIRST_TILE+37;
        case ':': return FIRST_TILE+38;
        case '/': return FIRST_TILE+39;
        case '-': return FIRST_TILE+40;
        case '+': return FIRST_TILE+41;
        case '%': return FIRST_TILE+42;
        case '@': return FIRST_TILE+43;
        case '*': return FIRST_TILE+44;
        case '<': return FIRST_TILE+45;
        case '>': return FIRST_TILE+46;
        case '^': return FIRST_TILE+47;
        case '~': return FIRST_TILE+48;
        case '=': return FIRST_TILE+49;
        case '!': return FIRST_TILE+50;
        case '#': return FIRST_TILE+51;
        case '&': return FIRST_TILE+52;
        default: return FIRST_TILE;
    }
}

static void clear_line(void) {
    memset(line_tiles, FIRST_TILE, WIDTH);
}

static void letters(uint8_t x, const char *s) {
    while (*s && x < WIDTH) line_tiles[x++] = character(*s++);
}

static void number_at(uint8_t x, uint16_t value, uint8_t digits) {
    static const uint16_t places[] = { 10000u, 1000u, 100u, 10u };
    uint8_t i, digit;
    if (value < 10u) {
        while (digits > 1u) {
            line_tiles[x++] = FIRST_TILE + 27u;
            digits--;
        }
    } else {
        for (i=0; i<4u; ++i) {
            uint16_t place = places[i];
            digit = 0;
            while (value >= place) {
                value -= place;
                ++digit;
            }
            if (digits >= 5u-i) line_tiles[x++] = FIRST_TILE + 27u + digit;
        }
    }
    line_tiles[x] = FIRST_TILE + 27u + (uint8_t)value;
}

static void card_line(uint8_t y, const char *s) {
    clear_line();
    letters(0,s);
    set_win_tiles(0,y,WIDTH,1,line_tiles);
}

static void card_number(uint8_t y, const char *label, uint16_t value, uint8_t digits) {
    clear_line();
    letters(0,label);
    number_at(18u-digits,value,digits);
    set_win_tiles(0,y,WIDTH,1,line_tiles);
}

static void open_card(uint8_t rows) {
    ui_set_pos(0,0);
    overlay_cut_scanline = rows * 8u - 1u;
    /* The next ride HUD must replace the card's first two lines. */
    hud_valid=0;
}

void maple_ui_init(void) BANKED {
    VBK_REG=VBK_BANK_1;
    set_bkg_data(FIRST_TILE,sizeof(type_tiles)/16u,type_tiles);
    fill_win_rect(0,0,WIDTH,MAX_ROWS,ATTR_FONT);
    VBK_REG=VBK_BANK_0;
    BkgPalette[7]=paper_inks;
    set_bkg_palette(7,1,(const palette_color_t *)&paper_inks);
    hud_valid=0;
}

void maple_ui_brief(void) BANKED {
    static const char *const days[] = {" MONDAY   ROUTE 01", " TUESDAY  ROUTE 02", " WEDNESDAY  ROUTE 03"};
    card_line(0,route_titles[maple_route_index]);
    card_line(1,days[maple_route_index]);
    if (maple_route_index == 0) {
        card_line(2," <>  STEER");
        card_line(3," ^   PEDAL FASTER");
        card_line(4," ~ B BRAKE");
        card_line(5," A   THROW TO ! FLAG");
        card_line(6," #   REFILL PAPERS");
    } else {
        card_line(2,maple_route_index == 1 ? " PALMS AT SUNDOWN" : " THE LAST DELIVERY");
        card_line(3,maple_route_index == 1 ? " WATCH FOR WALKERS" : " DOGS AFTER DARK");
        card_line(4," !   SIX SUBSCRIBERS");
        card_line(5," @   FIVE PAPERS");
        card_line(6," %   THREE LIVES");
    }
    card_line(7," > START / A   RIDE");
    open_card(8);
}

void maple_ui_pause(void) BANKED {
    card_line(0,"= ROUTE PAUSED =====");
    card_line(1,route_names[maple_route_index]);
    card_line(2," > START TO RESUME");
    open_card(3);
}

void maple_ui_hud(uint16_t score, uint8_t papers, uint8_t lives,
                  uint8_t delivered, uint8_t message, uint8_t block) BANKED {
    static const char *const notices[] = {
        "", "MAILBOX +150", "PORCH +100", "MISSED -25",
        "DAMAGE -75", "CRASH -50", "PAPERS REFILLED", "OUT OF PAPERS",
        "OFF TARGET", "< TOWARD HOUSES", "> RIDE WIDER", "THROW LATER",
        "THROW EARLIER", "ALREADY SERVED"
    };
    uint8_t i;
    if (message >= sizeof(notices)/sizeof(notices[0])) message = MAPLE_MSG_NONE;
    if (!hud_valid) {
        clear_line();
        line_tiles[0]=FIRST_TILE+44u;
        line_tiles[8]=FIRST_TILE+43u;
    }
    if (!hud_valid || last_score!=score) {
        number_at(1,score,5);
        if (hud_valid) set_win_tiles(1,0,5,1,line_tiles+1);
        last_score=score;
    }
    if (!hud_valid || last_papers!=papers) {
        number_at(9,papers,2);
        if (hud_valid) set_win_tiles(9,0,2,1,line_tiles+9);
        last_papers=papers;
    }
    if (!hud_valid || last_lives!=lives) {
        for (i=0;i<3u;++i) line_tiles[14+i]=FIRST_TILE+(i<lives?42u:52u);
        if (hud_valid) set_win_tiles(14,0,3,1,line_tiles+14);
        last_lives=lives;
    }
    if (!hud_valid) set_win_tiles(0,0,WIDTH,1,line_tiles);

    if (!hud_valid || last_message!=message) {
        clear_line();
        letters(0,message==MAPLE_MSG_NONE ? route_lots[maple_route_index] : notices[message]);
        if (message==MAPLE_MSG_NONE) {
            number_at(12,block,1);
            letters(13,"/8");
        }
        if (hud_valid) set_win_tiles(0,1,15,1,line_tiles);
        last_message=message;
    } else if (message==MAPLE_MSG_NONE && last_block!=block) {
        set_win_tile_xy(12,1,FIRST_TILE+27u+block);
    }
    last_block=block;
    if (!hud_valid || last_delivered!=delivered) {
        line_tiles[17]=FIRST_TILE+27u+delivered;
        if (hud_valid) set_win_tile_xy(17,1,line_tiles[17]);
        last_delivered=delivered;
    }
    if (!hud_valid) {
        letters(18,"/6");
        set_win_tiles(0,1,WIDTH,1,line_tiles);
        ui_set_pos(0,0);
        overlay_cut_scanline=15u;
        hud_valid=1;
    }
}

void maple_ui_end(uint8_t failed, uint16_t score, uint8_t delivered,
                  uint8_t missed, uint8_t broken, uint8_t lives, uint8_t total_delivered) BANKED {
    static const char *const next[] = {" > A / START   NEXT", " > A / START   NEXT", " > A / START  REPLAY"};
    card_line(0,failed ? "= GAME OVER ========" : (maple_route_index == 2 ? "= FINAL EDITION ====" : "= ROUTE COMPLETE ==="));
    card_line(1,route_names[maple_route_index]);
    card_number(2," TOTAL SCORE",score,5);
    clear_line();
    letters(0," DELIVERED");
    number_at(15,delivered,1);
    letters(16,"/6");
    set_win_tiles(0,3,WIDTH,1,line_tiles);
    card_number(4," MISSED",missed,1);
    card_number(5," DAMAGE",broken,1);
    card_number(6," LIVES",lives,1);
    if (!failed && maple_route_index == 2) {
        clear_line();
        letters(0," HOUSES SERVED");
        number_at(15,total_delivered,2);
        letters(17,"/18");
        set_win_tiles(0,7,WIDTH,1,line_tiles);
    } else {
        card_line(7,failed ? " RETRY THIS STREET" :
                    (maple_route_index == 0 ? " NEXT: SUNSET PALMS" : " NEXT: BLUE HOUR"));
    }
    card_line(8,failed ? " > A / START   RETRY" : next[maple_route_index]);
    open_card(9);
}
