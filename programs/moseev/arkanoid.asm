NOT_A equ 0x80 ;код команды not a
TRUE equ 0xff ;TRUE — все биты установлены
FALSE equ 0x00 ;FALSE — все биты сброшены
ldi c, 4 ;переходим к выводу названия игры в терминал
ldi d, start
set_bank: ;переключение банка памяти
  st c, bank
  jmp d
add_score: ;начисление очков
  ld a, score ;читаем текущее количество очков
  inc a
  st a, score
  ldi b, 118 ;если набрано 118 очков, значит, все блоки уничтожены
  sub b, a
  jnz d ;если условие не выполнено, продолжаем выполнение
  ;регистр B содержит 0
  st b, bank
  jmp win ;переходим к экрану победы
coord_to_pos: ;преобразование координат в адрес и позицию на дисплее
  ldi c, 7 ;выделяем номер позиции внутри байта
  and c, a
  shr a ;вычисляем адрес строки
  shr a
  shr a
  shl b
  add b, a
  ldi a, 0b10000000 ;формируем маску позиции
  shr_loop:
    shr a
    dec c
    jns shr_loop
  rcl a
  jmp d ;переходим к следующему этапу
key_read_jmp: ;переход к обработке движения ракетки
  clr c
  st c, bank
  jmp key_read
void db 0, 0, 0, 0, 0, 0, 0
bat_x db 6 ;центральная позиция ракетки

;параметры мяча
collision db 0 ;показывает, произошло ли столкновение по одной из осей
end_timer_x db 2 ;предельное значение таймера по оси X
end_timer_y db 2 ;предельное значение таймера по оси Y
timer_x db 1 ;таймер движения по оси X
timer_y db 1 ;таймер движения по оси Y
speed_x db 1 ;направление движения по оси X: 1 или −1
speed_y db 0 - 1 ;направление движения по оси Y: 1 или −1
x db 0x06
y db 0x0e

score db 0, 0 ;счёт игрока
terminal db 0, 0 ;терминал
in_out db 0b00110101 ;ввод-вывод: цветной дисплей, цифровой индикатор и терминал
bank db 0 ;банк
display_r db ;заставка
0b00000000, 0b00000000,
0b00000000, 0b01110000,
0b00000000, 0b11111100,
0b00000001, 0b11111110,
0b00000011, 0b11111111,
0b00000111, 0b11111111,
0b00000111, 0b11111111,
0b00000111, 0b11111110,
0b00000011, 0b11111110,
0b00000001, 0b11111100,
0b00000100, 0b11111000,
0b00000010, 0b01110000,
0b00000110, 0b00000000,
0b00001100, 0b00000000,
0b00011000, 0b00000000,
0b00110000, 0b00000000
display_b db
0b00110000, 0b00000000,
0b01011000, 0b01110000,
0b01111000, 0b00001100,
0b00110000, 0b00000010,
0b00000000, 0b00000001,
0b00000000, 0b00000001,
0b00000000, 0b00000001,
0b00000000, 0b00000010,
0b00000100, 0b00000010,
0b00000110, 0b00000100,
0b00000111, 0b00001000,
0b00001111, 0b10010000,
0b00011110, 0b00000000,
0b00111100, 0b00000000,
0b01111000, 0b00000000,
0b00110000, 0b00000000
;BANK KEY — обработка движения ракетки
;BANK DRAW BALL — отрисовка мяча
;BANK WIN — экран победы

;BANK KEY
key_read: ;обработка движения ракетки
  ;регистр C содержит 0
  st c, collision ;сбрасываем признак предыдущего столкновения
  ldi d, check_game_over_jmp ;заранее загружаем адрес перехода, чтобы сократить размер программы
  ld c, bat_x ;заранее загружаем координату ракетки
  ld a, in_out ;читаем состояние клавиатуры
  ldi b, 0x11 ;код клавиши влево
  sub a, b
  jz bat_left
  dec a ;код клавиши вправо (на 2 больше кода клавиши влево)
  dec a
  jnz d
bat_right: ;перемещение ракетки вправо
  ldi b, 0x5f ;правый байт изображения ракетки
  ld a, b
  shr a ;если есть перенос, ракетка находится у правого края и сдвиг невозможен
  jc d
  dec b ;левый байт изображения ракетки
  ld a, b
  shr a
  st a, b ;обновляем изображение на дисплее
  st a, 0x7e
  inc b ;правый байт изображения ракетки
  ld a, b
  rcr a ;сдвигаем, учитывая перенос
  st a, b
  st a, 0x7f
  inc c ;обновляем координату ракетки после сдвига вправо
  jmp d
bat_left: ;аналогичная обработка перемещения ракетки влево
  ldi b, 0x5e
  ld a, b
  shl a
  jc d
  inc b
  ld a, b
  shl a
  st a, b
  st a, 0x7f
  dec b
  ld a, b
  rcl a
  st a, b
  st a, 0x7e
  dec c
check_game_over_jmp:
  st c, bat_x ;сохраняем обновлённую координату ракетки
  ldi c, 2 ;переходим к проверке окончания игры
  ldi d, check_game_over
  jmp set_bank

;BANK DRAW BALL
draw_ball: ;отрисовка мяча
  ldi c, display_b
  add c, b
  ld d, c
  or d, a
  st d, c
  ldi c, display_r
  add c, b
  ld d, c
  or d, a
  st d, c
  jmp key_read ;переходим к обработке движения ракетки

;BANK WIN
win: ;победа
  ldi a, 0b00010000 ;включаем монохромный дисплей
  st a, in_out
  ldi b, win_loop
  ldi c, win_image
  ldi d, display_r
win_loop:
  ld a, c
  st a, d
  inc d
  inc c
  jnz b
hlt
void2 db 0, 0, 0, 0, 0
win_image db ;изображение победы
0b00000000, 0b00000000,
0b10001000, 0b00000000,
0b10001001, 0b10010010,
0b01010010, 0b01010010,
0b00100010, 0b01010010,
0b00100010, 0b01010010,
0b00100001, 0b10001110,
0b00000000, 0b00000000,
0b00000001, 0b00000001,
0b10001000, 0b00111001,
0b10001011, 0b00100101,
0b10101001, 0b00100101,
0b10101001, 0b00100100,
0b01010011, 0b10100101,
0b00000000, 0b00000000,
0b00000000, 0b00000000
;Банк 2: BANK X AND Y — обработка столкновений мяча с боковыми границами
check_game_over: ;проверка условия окончания игры
  ld b, y ;читаем координату Y мяча
  ldi d, 15 ;если Y = 15 (нижний ряд), значит, мяч не был отбит и игрок проиграл
  cmp d, b
  jz game_over_jmp
test_x: ;проверка столкновения с левой или правой границей
  ld a, x ;читаем координату X мяча
  ld c, speed_x ;читаем направление движения по оси X
  add a, c ;смещаем координату по направлению движения
  js collision_x ;если координата стала отрицательной, мяч столкнулся с левой границей
  ;регистр D содержит значение 15
  cmp d, a ;если координата превысила 15, мяч столкнулся с правой границей
  jc collision_x
  ;регистр B уже содержит координату Y
  ldi d, check_blue_x ;преобразуем координаты в адрес и маску позиции
  jmp coord_to_pos
check_blue_x: ;проверка столкновения с синим блоком
  ldi c, display_b
  add c, b
  ld d, c ;если мяч столкнулся с блоком, переходим к его удалению
  and d, a
  jnz collision_block_x
check_red_x: ;проверка столкновения с красным блоком
  ldi c, display_r
  add c, b
  ld d, c ;если мяч столкнулся с блоком, меняем его цвет
  and d, a
  jz test_y
  ld d, c ;удаляем красный блок
  xor d, a
  st d, c
  ldi c, display_b
  add c, b
collision_block_x: ;если столкновение произошло с синим блоком, удаляем его
  ;если столкновение произошло с красным блоком, вместо него появляется синий
  ld d, c
  xor d, a
  st d, c
  ldi d, collision_x ;начисляем очки
  jmp add_score
collision_x:
  ld d, speed_x ;меняем направление движения по оси Y
  neg d
  st d, speed_x
  ldi d, TRUE ;устанавливаем столкновение
  st d, collision
test_y: ;проверка столкновения с верхней или нижней границей
  ld b, y ;читаем координату Y мяча
  ld c, speed_y ;смещаем координату по направлению движения
  add b, c
  js collision_y_jmp ;если координата стала отрицательной, мяч столкнулся с верхней границей
  ld a, x ;преобразуем координату в адрес и маску позиции
  ldi d, check_blue_y
  jmp coord_to_pos
check_blue_y: ;проверка столкновения с синим блоком
  ldi c, display_b
  add c, b
  ld d, c
  and d, a
  jnz collision_block_y
check_red_y: ;проверка столкновения с красным блоком
  ldi c, display_r
  add c, b
  ld d, c
  and d, a
  jz test_xy_jmp
  ld d, c
  xor d, a
  st d, c
  ldi c, display_b
  add c, b
collision_block_y:
  ldi d, 31 ;если мяч находится в нижнем ряду, значит, он коснулся ракетки
  ;в этом случае не нужно удалять часть ракетки и начислять очки
  sub d, b
  shr d
  jz collision_y_jmp
  ld d, c
  xor d, a
  st d, c
  ldi d, collision_y_jmp
  jmp add_score
collision_y_jmp: ;продолжение обработки столкновения в банке 3
  ldi c, 3
  ldi d, collision_y
  jmp set_bank
test_xy_jmp: ;если столкновения не было, переходим к проверке диагонального перемещения мяча
  ldi c, 3
  ldi d, test_xy
  jmp set_bank
game_over_jmp: ;переход к экрану поражения
  ldi c, 5
  ldi d, game_over
  jmp set_bank
void3 db 0, 0, 0, 0, 0, 0, 0
;Банк 3: BANK COLLISION Y — обработка столкновений по оси Y
;BANK XY — проверка столкновений при диагональном перемещении мяча

;BANK COLLISION Y
collision_y:
  ld d, speed_y ;меняем направление движения по оси Y
  neg d
  st d, speed_y
  ldi d, TRUE ;устанавливаем столкновение
  st d, collision
check_collision_bat:
  ld b, y ;если мяч находится в предпоследнем ряду, значит, он коснулся ракетки
  ldi d, 14
  cmp d, b
  jnz test_xy
  ldi d, update_timer ;заранее загружаем адрес перехода, чтобы сократить размер программы
  ldi c, 6 ;заранее записываем значение 6, чтобы сократить размер программы
  ld a, x ;если мяч коснулся центра ракетки, уменьшаем горизонтальную составляющую скорости
  ld b, bat_x
  cmp b, a
  jz bat_center
bat_edge: ;увеличиваем горизонтальную составляющую скорости
  ld a, end_timer_x ;читаем таймер движения по оси X
  dec a ;уменьшаем значение, чтобы мяч чаще перемещался по оси X
  dec a
  jz bat_edge2 ;значение таймера должно оставаться больше нуля
  st a, end_timer_x ;сохраняем обновлённое значение таймера
  jmp d
bat_edge2:
  ld b, end_timer_y ;читаем таймер движения по оси Y
  inc b ;увеличиваем значение, чтобы мяч реже перемещался по оси Y
  inc b
  cmp c, b ;если превышен предел (6), оставляем прежнее значение
  jc d
  st b, end_timer_y ;сохраняем обновлённое значение таймера
  jmp d
bat_center: ;уменьшаем горизонтальную составляющую скорости
  ;аналогично обработке столкновения с краем ракетки, но мяч чаще движется по оси Y и реже — по оси X
  ld b, end_timer_y
  dec b
  dec b
  jz bat_center2
  st b, end_timer_y
  jmp d
bat_center2:
  ld a, end_timer_x
  inc a
  inc a
  cmp c, a
  jc d
  st a, end_timer_x
update_timer: ;обновляем таймеры, чтобы после столкновения с ракеткой мяч сразу начал движение в обратном направлении
  ld c, end_timer_x
  ld d, end_timer_y
  dec c
  dec d
  st c, timer_x
  st d, timer_y

;BANK XY
test_xy:
  ld c, collision ;если произошло столкновение с одной из границ мяча,
  ;пропускаем проверку диагонального столкновения и переходим к управлению ракеткой
  test c
  jnz key_read_jmp
  ld a, x ;читаем координаты мяча
  ld b, y
  ld c, speed_x ;смещаем координаты в соответствии с направлением движения
  ld d, speed_y
  add a, c
  add b, d
  ldi d, check_blue_xy ;преобразуем координаты в адрес и маску позиции
  jmp coord_to_pos
check_blue_xy: ;проверка столкновения с синим блоком
  ldi c, display_b
  add c, b
  ld d, c
  and d, a
  jnz collision_block_xy_jmp
check_red_xy: ;проверка столкновения с красным блоком
  ldi c, display_r
  add c, b
  ld d, c
  and d, a
  jz move_jmp
  ld d, c
  xor d, a
  st d, c
collision_block_xy_jmp: ;продолжение обработки столкновения в банке 4
  ldi c, 4
  ldi d, collision_block_xy
  jmp set_bank
move_jmp: ;переход к перемещению мяча
  ldi c, 4
  ldi d, move
  jmp set_bank
void4 db 0, 0, 0, 0, 0, 0, 0, 0
;BANK 4: BANK TITLE - вывод названия игры в терминал
;BANK COLLISION XY — обработка диагонального столкновения мяча
;BANK MOVE — перемещение мяча

;BANK TITLE
title db "\n\n\nDIONAKRA  " ;название игры в обратном порядке
start:
  ldi b, title_loop
  ldi c, start - 1
  ldi d, terminal
title_loop:
  ld a, c
  st a, d
  dec c
  js b
ldi c, 5 ;переходим к очистке дисплея
ldi d, clear_display
jmp set_bank

;BANK COLLISION XY
collision_block_xy:
  ldi d, 31 ;аналогично обработке столкновения по оси Y
  sub d, b
  shr d
  jz collision_xy
  ldi c, display_b
  add c, b
  ld d, c
  xor d, a
  st d, c
  ldi d, collision_xy
  jmp add_score
collision_xy:
  ld c, speed_x ;меняем направление движения по обеим осям
  ld d, speed_y
  neg c
  neg d
  st c, speed_x
  st d, speed_y
  jmp key_read_jmp ;переходим к обработке движения ракетки

;BANK MOVE
move:
  ld a, x ;читаем текущие координаты мяча
  ld b, y
  ldi d, delete_ball
  jmp coord_to_pos
delete_ball: ;стираем изображение мяча с дисплея
  ldi c, display_b
  add c, b
  ld d, c
  xor d, a
  st d, c
  ldi c, display_r
  add c, b
  ld d, c
  xor d, a
  st d, c
test_move_x:
  ld a, timer_x ;читаем текущее значение таймера
  ld b, end_timer_x ;если таймер достиг предельного значения, перемещаем мяч
  inc a
  cmp b, a
  jnz save_timer_x
move_x:
  clr a
  ld b, x
  ld c, speed_x
  add b, c
  st b, x
save_timer_x:
  st a, timer_x ;обновляем значение таймера
test_move_y: ;аналогично таймеру X, но для оси Y
  ld a, timer_y
  ld b, end_timer_y
  inc a
  cmp b, a
  jnz save_timer_y
move_y:
  clr a
  ld b, y
  ld c, speed_y
  add b, c
  st b, y
save_timer_y:
  st a, timer_y
move_ball:
  ld a, x ;читаем обновлённые координаты мяча
  ld b, y
  ldi d, draw_ball_jmp
  jmp coord_to_pos
draw_ball_jmp: ;переходим к отрисовке мяча
  clr c
  ldi d, draw_ball
  jmp set_bank
void5 db 0, 0
;BANK 5: BANK START - содержит натсройку игрового поля
;BANK GAME OVER — экран поражения

;BANK START
clear_display: ;очищаем область заставки на дисплее
  clr a
  ldi b, clear_display_loop
  ldi d, display_r
clear_display_loop:
  st a, d
  inc d
  jns b
show_score:
  ;регистр A уже содержит 0
  st a, score ;выводим 0 на цифровой индикатор
red_blocks: ;отрисовываем красные блоки
  ldi d, display_r + 4
blocks_start:
  ldi b, blocks_size
  ldi c, blocks
blocks_loop:
  ld a, c
func: nop ;команда, которая будет заменена при настройке цвета блоков
  st a, d
  inc c
  inc d
  dec b
  jnz blocks_loop
blocks_loop_jmp:
  jmp blue_blocks ;адрес перехода, который будет изменён при настройке отрисовки блоков
blue_blocks:
  ldi a, NOT_A ;заменяем команду: синие блоки формируются инверсией красных
  st a, func
  ldi a, set_bat_ball ;изменяем адрес перехода для следующего этапа
  st a, blocks_loop_jmp + 1
  ldi d, display_b + 4
  jmp blocks_start ;повторяем вывод для синих блоков
set_bat_ball: ;отрисовываем мяч и ракетку
  ldi a, 0b00000111
  st a, display_r + 30
  st a, display_b + 30
  ldi a, 0b00000010
  st a, display_r + 28
  st a, display_b + 28
  clr c ;переходим к обработке движения ракетки
  ldi d, key_read
  jmp set_bank
blocks db ;шаблон расположения блоков
0b00000000, 0b00000000,
0b00010100, 0b00101000,
0b00111110, 0b01111100,
0b00011100, 0b00111000,
0b00001000, 0b00010000,
0b00000000, 0b00000000
blocks_size equ $ - blocks

;BANK GAME OVER
game_over: ;экран поражения
  ldi a, 0b00010000 ;включаем монохромный дисплей
  st a, in_out
  ldi b, game_over_loop
  ldi c, game_over_image
  ldi d, display_r
game_over_loop: ;выводим изображение Game Over
  ld a, c
  st a, d
  inc d
  inc c
  jnz b
hlt
void6 db 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
game_over_image db ;изображение экрана поражения
0b00000000, 0b00000000,
0b00000000, 0b00000000,
0b01100000, 0b00000000,
0b10001001, 0b10100010,
0b10100101, 0b01010101,
0b10101101, 0b01010110,
0b01101101, 0b01010011,
0b00000000, 0b00000000,
0b00000000, 0b00000000,
0b01100000, 0b00000000,
0b10010101, 0b00100111,
0b10010101, 0b01010100,
0b10010101, 0b01100100,
0b01100010, 0b00110100,
0b00000000, 0b00000000,
0b00000000, 0b00000000
