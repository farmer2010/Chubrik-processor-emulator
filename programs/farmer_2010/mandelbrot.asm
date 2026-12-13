.set_terminal_w 12
.set_terminal_h 4

;WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW
;W                        ОБЩАЯ ОБЛАСТЬ                        W
;WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW

jmp start

;###############################################################
change_bank:;переход между банками. c - индекс банка, d - индекс перехода
st c, bank
jmp d
;###############################################################

buffer db 0,0,0,0

out db 0,0,0,0
buf db  0b00000000,0b00000000
reg2 db 0b11111111,0b00000000
reg1 db 0b11111111,0b00000000

index equ buffer
index2 equ buffer + 1
sign equ buffer + 3

multiply:
;a - адрес перехода
st a, fn_out_index

clr a
ldi b, sign
ldi c, 7
clear_cycle:
	st a, b
	inc b
dec c
jnz clear_cycle


jmp mul_cycle_continue

void db 0,0,0,0,0,0,0,0,0,0, 0,0,0,0,0,0,0,0,0,0, 0,0,0,0,0,0,0

terminal_input db 0;0x3C
terminal_graphics db 0;0x3D
connect db 0b00000001;0x3E
bank db 1;0x3F

mul_cycle_continue:


ldi a, 16
mul_cycle:
	mov b, a
	ld c, reg1
	ld d, reg1 + 1
	find_bit_cycle:
		shl d
		rcl c
	dec b
	jnz find_bit_cycle
	;
	jnc not_add
		st a, index
		ldi a, 4
		st a, index2
		ldi a, reg2 + 1
		ldi b, out + 3
		cmp a, b;clear C
		add_cycle:
			ld c, a
			ld d, b
			adc d, c
			st d, b
			dec a
			dec b
		ld d, index2
		dec d
		st d, index2
		jnz add_cycle
		;
		ld a, index
	not_add:
	ldi b, 4
	ldi c, reg2 + 1
	cmp c, b;clear C
	shift_cycle:
		ld d, c
		rcl d
		st d, c
		dec c
	dec b
	jnz shift_cycle
dec a
jnz mul_cycle

ld a, out + 1
ld b, out + 2

fn_out_index equ $ + 1
jmp 0



;WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW
;W                        ОСНОВНОЙ ЦИКЛ                        W
;WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW
.bank
BANK_MAIN equ @

iter_x db 0
iter_y db 0
byte_ind db 0
byte db 0

start:

ldi a, $ + 4
jmp multiply

ld c, sign
hlt

ldi a, 4
st a, iter_y
y_cycle:
	ldi a, 72
	st a, iter_x
	x_cycle:
		ldi a, 8
		st a, byte_ind
		byte_cycle:
			rnd d
			ld a, byte
			shl a
			test d
			jns not_set_pixel
				inc a
			not_set_pixel:
			st a, byte
		ld a, byte_ind
		dec a
		st a, byte_ind
		jnz byte_cycle
		;
		ld d, byte
		st d, terminal_graphics
		clr d
		st d, byte
	ld a, iter_x
	dec a
	st a, iter_x
	jnz x_cycle
ld a, iter_y
dec a
st a, iter_y
jnz y_cycle



hlt
