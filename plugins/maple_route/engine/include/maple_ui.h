#ifndef MAPLE_UI_H
#define MAPLE_UI_H

#include <gbdk/platform.h>
#include <stdint.h>

#define MAPLE_MSG_NONE   0u
#define MAPLE_MSG_BOX    1u
#define MAPLE_MSG_PORCH  2u
#define MAPLE_MSG_MISS   3u
#define MAPLE_MSG_DAMAGE 4u
#define MAPLE_MSG_CRASH  5u
#define MAPLE_MSG_REFILL 6u
#define MAPLE_MSG_EMPTY  7u
#define MAPLE_MSG_LANDED 8u
#define MAPLE_MSG_CLOSER 9u
#define MAPLE_MSG_WIDER  10u
#define MAPLE_MSG_LATER  11u
#define MAPLE_MSG_EARLIER 12u
#define MAPLE_MSG_SERVED 13u

void maple_ui_init(void) BANKED;
void maple_ui_brief(void) BANKED;
void maple_ui_hud(uint16_t score, uint8_t papers, uint8_t lives,
                  uint8_t delivered, uint8_t message, uint8_t block) BANKED;
void maple_ui_end(uint8_t failed, uint16_t score, uint8_t delivered,
                  uint8_t missed, uint8_t broken, uint8_t lives, uint8_t total_delivered) BANKED;
void maple_ui_pause(void) BANKED;

#endif
