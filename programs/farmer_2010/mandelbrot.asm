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

buffer db 0,0,0,0,0,0

out db 0,0,0,0
reg1 db 0b00000010,0b10000000
buf db 0b00000000,0b00000000
reg2 db 0b00000010,0b00000000

index equ buffer + 4
index2 equ buffer + 5

multiply:
start:
;a - адрес перехода
st a, fn_out_index

ld a, reg1
test a
jns num1_positive
	clr c
	clr d
	ld b, reg1 + 1
	sub d, b
	sbb c, a
	st c, reg1
	st d, reg1 + 1
num1_positive:

ld a, reg2
test a
jns num2_positive
	clr c
	clr d
	ld b, reg2 + 1
	sub d, b
	sbb c, a
	st c, reg2
	st d, reg2 + 1
num2_positive:

ldi a, 16
mul_cycle:
	mov b, a
	ld c, reg1
	jmp mul_cycle_continue

terminal_input db 0;0x3C
terminal_graphics db 0;0x3D
connect db 0b00000001;0x3E
bank db 1;0x3F

mul_cycle_continue:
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
	ld c, reg2
	ld d, reg2 + 1
	shl d
	rcl c
	st c, reg2
	st d, reg2 + 1
	ld c, buf
	ld d, buf + 1
	rcl d
	rcl c
	st c, buf
	st d, buf + 1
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

x equ buffer
y equ buffer + 1
byte_ind equ buffer + 2
byte equ buffer + 3

;start:

ldi a, 4
st a, y
y_cycle:
	ldi a, 72
	st a, x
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
	ld a, x
	dec a
	st a, x
	jnz x_cycle
ld a, y
dec a
st a, y
jnz y_cycle



hlt
