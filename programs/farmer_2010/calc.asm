.set_terminal_w 16
.set_terminal_h 10

ZERO equ 0x30

;WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW
;W                        ОБЩАЯ ОБЛАСТЬ                        W
;WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW

jmp start

;###############################################################
change_bank:;переход между банками. c - индекс банка, d - индекс перехода
st c, bank
jmp d
;###############################################################

buffer db 0,0,0

num1_sign db 0
number1 db 0x10,0x00,0x00,0x00,0x00,
		   0x00,0x00,0x00,0x00,0x00,
		   0x00,0x00,0x00,0x00,0x01

num2_sign db 0
number2 db 0x00,0x00,0x00,0x00,0x00,
		   0x00,0x00,0x00,0x00,0x00,
		   0x00,0x00,0x00,0x00,0x00

num3_sign db 0
number3 db 0x00,0x00,0x00,0x00,0x00,
		   0x00,0x00,0x00,0x00,0x00,
		   0x00,0x00,0x00,0x00,0x00

void db 0,0

indicator1 db 0;0x3A
indicator2 db 0;0x3B
terminal_input db 0;0x3C
terminal_graphics db 0;0x3D
connect db 0b00000001;0x3E
bank db 1;0x3F

;###############################################################
load_number:;a - адрес числа, b - индекс цифры, d - адрес перехода

mov c, b
shr b
add a, b

ld b, a

shr c
jc load_odd_weight
	shr b
	shr b
	shr b
	shr b
load_odd_weight:
ldi c, 0x0F
and b, c

jmp d
;###############################################################


;###############################################################
div10:;a - число, d - адрес перехода

ldi c, 10
clr b
div_cycle:
cmp a, c
jc div_cycle_end
	sub a, c
	inc b
jmp div_cycle
div_cycle_end:

;a - остаток, b - результат деления
jmp d
;###############################################################

;WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW
;W                   ВЫВОД ЧИСЛА В ТЕРМИНАЛ                    W
;WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW
.bank
num_addr db number1
num_index db 0

start:

print_cycle:
	ld a, num_addr
	ld b, num_index
	ldi d, $ + 4
	jmp load_number
	ldi a, ZERO
	add a, b
	st a, terminal_input
ld a, num_index
inc a
st a, num_index
ldi b, 30
sub a, b
jnz print_cycle


hlt
