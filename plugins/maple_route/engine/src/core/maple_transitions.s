.module maple_transitions

.include "vm.i"
.include "macro.i"

.area _CODE_255

; Raise the usual scene switch in a VM context so GB Studio loads the new
; backdrop, palettes, actors, scroll limits and matching scene init script.
___bank_maple_go_sunset = 255
.globl ___bank_maple_go_sunset
_maple_go_sunset::
    VM_RAISE EXCEPTION_CHANGE_SCENE, 3
        IMPORT_FAR_PTR_DATA _scene_routesunset
    VM_STOP

___bank_maple_go_blue = 255
.globl ___bank_maple_go_blue
_maple_go_blue::
    VM_RAISE EXCEPTION_CHANGE_SCENE, 3
        IMPORT_FAR_PTR_DATA _scene_routeblue
    VM_STOP

___bank_maple_go_title = 255
.globl ___bank_maple_go_title
_maple_go_title::
    VM_RAISE EXCEPTION_CHANGE_SCENE, 3
        IMPORT_FAR_PTR_DATA _scene_title
    VM_STOP
