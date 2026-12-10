/* GB Studio 4.3.0-e1 double buffer. Submit the route's metasprites after the
   stock actors have drawn and before the active OAM page is handed to VBlank. */
#ifndef _SHADOW_H_INCLUDE
#define _SHADOW_H_INCLUDE
#include "actor.h"
#include "data_manager.h"
#include "states/maple.h"

extern volatile OAM_item_t shadow_OAM2[40];
inline void toggle_shadow_OAM(void) {
    if (_shadow_OAM_base == (UBYTE)((UWORD)&shadow_OAM >> 8)) {
        __render_shadow_OAM = (UBYTE)((UWORD)&shadow_OAM2 >> 8);
    } else {
        __render_shadow_OAM = (UBYTE)((UWORD)&shadow_OAM >> 8);
    }
    allocated_hardware_sprites = 0;
}
inline void activate_shadow_OAM(void) {
    if (scene_type == SCENE_TYPE_MAPLE) maple_render();
    hide_sprites_range(allocated_hardware_sprites, MAX_HARDWARE_SPRITES);
    _shadow_OAM_base = __render_shadow_OAM;
}
#endif
