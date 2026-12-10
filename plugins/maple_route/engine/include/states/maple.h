#ifndef STATE_MAPLE_H
#define STATE_MAPLE_H
#include <gbdk/platform.h>
#include <stdint.h>
extern uint8_t maple_route_index;
void maple_init(void) BANKED;
void maple_update(void) BANKED;
void maple_render(void) BANKED;
#endif
