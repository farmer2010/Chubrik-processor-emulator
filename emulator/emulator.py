import os
import crossfiledialog
from random import randint as rand
from compiler import *
from compiler_v1 import *
from utils import *
from constant import *
import pygame
pygame.init()

def get_symbol(ind, scale=8):
    img = pygame.Surface((6, 8))
    x = (ind % 16) * 6
    y = (ind // 16) * 8
    img.blit(texture, (-x, -y))
    img = pygame.transform.scale(img, (6 * scale, 8 * scale))
    return(img)

def generate_symbol(data, scale=8):
    img = pygame.Surface((6, 8))
    img.fill((255, 255, 255))
    for x in range(6):
        for y in range(8):
            if data[x] & (2 ** y):
                pygame.draw.rect(img, (0, 0, 0), (x, y, 1, 1))
    img = pygame.transform.scale(img, (6 * scale, 8 * scale))
    return(img)

def dec_to_bin(num):
    out = ""
    for i in range(8):
        if num > 2 ** (7 - i):
            out += "1"
        else:
            out += "0"
    return(out)

def bin_to_dec(num):
    out = 0
    for i in range(len(num)):
        out += int(num[i]) * 2 ** (len(num) - 1 - i)
    return(out)

def to_signed(x):
    if x > 127:
        return(x - 256)
    else:
        return(x)

def to_unsigned(x):
    if x < 0:
        return(x + 256)
    else:
        return(x)

class Emulator():
    def __init__(self, console_w=12, console_h=4, version=1):
        self.console_w = console_w
        self.console_h = console_h
        self.bank = 1
        self.memory = [0 for i in range(128 * 256)]
        #память. область с 0 по 127 - общая, не является банком. Счет банков идет с 1, число 0 подключает банк 1.
        #память общая, содержит 32 кб данных. Каждый блок содержит 128 байт.
        dw = W * 0.75 - 256 + 150 - 300 - 100
        dh = H - 30 - 100
        self.console_scale = max(int(min(dw / (console_w * 6), dh / (console_h * 8))), 1)
        self.font = [get_symbol(i, scale=self.console_scale) for i in range(256)]#шрифт для консоли
        self.console = [[self.font[0] for x in range(console_w)]for y in range(console_h)]#консоль
        self.console_index = 0#положение курсора консоли
        self.console_buffer = []#когда тут накопятся 6 байт, в консоль выведется графический символ
        self.toggle_keys = 0
        self.toggle_key = 0
        self.bell = 0#состояние звонка
        self.stop = 0#была ли программа остановлена
        self.breakpoint = 0
        self.pause = 1
        self.version = version#0 - компьютер v1, 1 - компьютер v2
        #
        self.reg = [0, 0, 0, 0]#регистры
        self.flags = [0, 0, 0, 0]#флаги
        #
        self.index = 0#program counter
        #
        self.enable_display = 0#0 - нет, 1 - монохромный, 2 - цветной
        self.enable_indicator = 0#0 - нет, 1 - беззнаковый, 2 - знаковый
        self.enable_console = 0#0 - выкл, 1 - вкл
        #
        #
        #
        self.indicator_b1 = 0#цифровой индикатор - байт 1(младший)
        self.indicator_b2 = 0#байт 2(старший)
        #
        self.pixel_size = 32
        self.display = pygame.Surface((16 * self.pixel_size, 16 * self.pixel_size))#текстура дисплея
        self.display.fill((255, 255, 255))
        self.colors = [[[0, 0] for y in range(16)]for x in range(16)]#массив цветов дисплея [red, blue]
        self.update_colors = [[0 for y in range(16)]for x in range(16)]#нужно ли перерисовывать пиксель
        #
        self.speed = 500#скорость в тиках в секунду
        self.tick_count = 0
        #
        self.opers_count = 0
        self.opers_types_count = [0 for x in range(256)]
        #
        self.filename = ""
        self.compilation_console = ""
        self.compilation_error = 0
        self.file_not_found = 0
        self.invalid_console_scale = 0
        #
        global s, c
        if self.version == 1:
            s = 1
            c = 2
        elif self.version == 0:
            c = 1
            s = 2

    #
    #ЗАГРУЗКА/ОЧИСТКА
    #

    def clear(self):
        self.bank = 1
        self.memory = [0 for i in range(128 * 256)]
        self.reg = [0, 0, 0, 0]#регистры
        self.flags = [0, 0, 0, 0]#флаги
        self.index = 0#program counter
        #
        self.bell = 0#состояние звонка
        self.stop = 0#была ли программа остановлена
        self.breakpoint = 0
        self.enable_display = 0#0 - нет, 1 - монохромный, 2 - цветной
        self.enable_indicator = 0#0 - нет, 1 - беззнаковый, 2 - знаковый
        self.enable_console = 0#0 - выкл, 1 - вкл
        #
        self.console = [[self.font[0] for x in range(self.console_w)] for y in range(self.console_h)]#консоль
        self.console_index = 0#положение курсора консоли
        self.console_buffer = []#когда тут накопятся 6 байт, в консоль выведется графический символ
        #
        self.indicator_b1 = 0#цифровой индикатор - байт 1(младший)
        self.indicator_b2 = 0#байт 2(старший)
        #
        self.display.fill((255, 255, 255))
        self.colors = [[[0, 0] for y in range(16)] for x in range(16)]#массив цветов дисплея [red, blue]
        self.update_colors = [[0 for y in range(16)] for x in range(16)]#нужно ли перерисовывать пиксель
        #
        self.compilation_console = ""
        self.compilation_error = 0
        self.file_not_found = 0
        #
        self.tick_count = 0
        #
        self.opers_count = 0
        self.opers_types_count = [0 for x in range(256)]

    def load(self):
        pygame.display.set_caption(self.filename.split("\\")[-1] + " - " + emuname)
        self.clear()
        if not self.invalid_console_scale:
            if self.filename != "":
                #
                if self.version == 1:
                    res = compile(self.filename)
                    code = res[0]
                    self.compilation_console = res[1]
                    if res[2]:
                        self.compilation_error = 1
                    else:
                        param = res[3]
                        if param["speed"] != -1:
                            self.speed = param["speed"]
                        w = self.console_w if param["terminal_w"] == -1 else param["terminal_w"]
                        h = self.console_h if param["terminal_h"] == -1 else param["terminal_h"]
                        if w != self.console_w and h != self.console_h:
                            self.change_console_scale(w, h)
                        for i in range(len(code)):  #во время загрузки программы можно переключать режим работы дисплея,
                            self.memory[i] = code[i]#писать данные на дисплей, но нельзя переключать банки памяти
                            if i >= 0x3A and i <= 0x7F and i != 0x3D and i != 0x3C:
                                self.update_ports(i, code[i])
                elif self.version == 0:
                    file = open(self.filename, "r", encoding="utf-8")
                    txt = file.read()
                    file.close()
                    #
                    res = compile_v1(txt)
                    code = res[0]
                    self.compilation_console = ""
                    t = "Restart: " + self.filename
                    self.compilation_console += f"=={"=" * max(len(t), 100)}==\n"
                    self.compilation_console += f"=={" " * int(50 - len(t) / 2)}{t}{" " * math.ceil(50 - len(t) / 2)}==\n"
                    self.compilation_console += f"=={"=" * max(len(t), 100)}==\n\n"
                    self.compilation_console += res[1]
                    if res[2]:
                        self.compilation_error = 1
                    else:
                        for i in range(len(code)):
                            self.memory[i] = code[i]
                            if i >= 0x3E and i <= 0x5F:
                                self.update_ports(i, code[i])

    def change_console_scale(self, w, h):
        if w != 0 and h != 0:
            self.console_w = w
            self.console_h = h
            dw = W * 0.75 - 256 + 150 - 300 - 100
            dh = H - 30 - 100
            self.console_scale = max(int(min(dw / (self.console_w * 6), dh / (self.console_h * 8))), 1)
            self.font = [get_symbol(i, scale=self.console_scale) for i in range(256)]#шрифт для консоли
            self.console = [[self.font[0] for x in range(self.console_w)] for y in range(self.console_h)]#консоль
            self.invalid_console_scale = 0
        else:
            self.invalid_console_scale = 1

    #
    #СОХРАНЕНИЕ/ЗАГРУЗКА СОСТОЯНИЯ ЭМУЛЯТОРА
    #

    def save_state(self, filename):
        out = []
        #
        out.append(self.version)
        out.append(self.console_w)
        out.append(self.console_h)
        out.append((self.speed & 0xFF0000) >> 16)
        out.append((self.speed & 0xFF00) >> 8)
        out.append(self.speed & 0xFF)
        out.append((self.enable_display << 4) | (self.enable_indicator << 2) | self.enable_console)
        out.append(self.console_index)
        out.append(len(self.console_buffer))
        for n in range(6):
            if n < len(self.console_buffer):
                out.append(self.console_buffer[n])
            else:
                out.append(0)
        out.append(self.index)
        out.append(self.bank)
        out.append(self.reg[0])
        out.append(self.reg[1])
        out.append(self.reg[2])
        out.append(self.reg[3])
        out.append(self.flags[0] * 0b1000 | self.flags[1] * 0b0100 | self.flags[2] * 0b0010 | self.flags[3] * 0b0001)
        #
        out += self.memory
        #
        b = 0
        ind = 0
        for i in range(2):
            for y in range(16):
                for x in range(16):
                    b = b << 1
                    b = b | self.colors[x][y][i]
                    ind += 1
                    if ind >= 8:
                        ind = 0
                        out.append(b)
                        b = 0
        #
        for x in range(self.console_w):
            for y in range(self.console_h):
                symb_img = self.console[y][x]
                for ix in range(6):
                    byte_buff = 0
                    for iy in range(8):
                        byte_buff = byte_buff << 1
                        if symb_img.get_at((ix * self.console_scale, (7 - iy) * self.console_scale))[0] == 0:
                            byte_buff = byte_buff | 1
                    out.append(byte_buff)
        #
        file = open(filename, "wb")
        file.write(bytes(out))
        file.close()

    def load_state(self, filename):
        global s, c
        self.clear()
        pygame.display.set_caption(filename.split("\\")[-1] + " - " + emuname)
        #
        VERSION_IND = 0
        CW_IND = 1
        CH_IND = 2
        SPD_IND = 3
        CONNECT_IND = 6
        CONS_IND_IND = 7
        CONS_BUF_SIZE_IND = 8
        CONS_BUF_IND = 9
        IND_IND = 15
        BANK_IND = 16
        A_IND = 17
        B_IND = 18
        C_IND = 19
        D_IND = 20
        FLAGS_IND = 21
        MEM_IND = 22
        DISP_IND = 32768 + 22
        TERM_IND = 32768 + 22 + 64
        #
        file = open(filename, "rb")
        data = file.read()
        file.close()
        #
        self.version = data[VERSION_IND]
        if self.version == 1:
            s = 1
            c = 2
        elif self.version == 0:
            c = 1
            s = 2
        self.change_console_scale(data[CW_IND], data[CH_IND])
        self.speed = (data[SPD_IND] << 16) | (data[SPD_IND + 1] << 8) | data[SPD_IND + 2]
        self.enable_display = (data[CONNECT_IND] & 0b00110000) >> 4
        self.enable_indicator = (data[CONNECT_IND] & 0b00001100) >> 2
        self.enable_console = data[CONNECT_IND] & 0b00000001
        #
        self.console_index = data[CONS_IND_IND]
        self.console_buffer = []
        for i in range(data[CONS_BUF_SIZE_IND]):
            self.console_buffer.append(data[CONS_BUF_IND + i])
        #
        self.index = data[IND_IND]
        self.bank = data[BANK_IND]
        self.reg[0] = data[A_IND]
        self.reg[1] = data[B_IND]
        self.reg[2] = data[C_IND]
        self.reg[3] = data[D_IND]
        self.flags = [(data[FLAGS_IND] & (2 ** (3 - i))) > 0 for i in range(4)]
        for i in range(32768):
            self.memory[i] = data[MEM_IND + i]
        #
        for i in range(2):
            for x in range(16):
                for y in range(16):
                    self.colors[x][y][i] = (data[DISP_IND + i * 32 + y * 2 + ((x & 0b1000) >> 3)] & (2 ** (7 - (x & 0b0111)))) > 0
                    self.update_colors[x][y] = 1
        #
        for x in range(self.console_w):
            for y in range(self.console_h):
                b = []
                for i in range(6):
                    b.append(data[TERM_IND + x * 6 * self.console_h + y * 6 + i])
                self.console[y][x] = generate_symbol(b, self.console_scale)
                b = []
        self.update_display()

    #
    #ВВОД/ВЫВОД
    #

    def write(self, ind, value):
        if ind < 128:
            self.memory[ind] = value
            if (ind >= 0x3A and self.version == 1) or (0x3E <= ind <= 0x5F and self.version == 0):
                self.update_ports(ind, value)
            if ind == 0x3F and self.version == 1:
                self.bank = max(value, 1)
        else:
            self.memory[ind + (self.bank - 1) * 128] = value#если индекс выходит за общую область, пишем данные в нужный банк

    def read(self, ind):
        if ind < 128:
            if ind == 0x3E and self.version == 1:#при считывании с порта 3E он обнуляется, потому что в него идет ввод с клавиатуры
                d = self.memory[ind]
                self.memory[ind] = 0
                return(d)
            return(self.memory[ind])
        else:
            return(self.memory[ind + (self.bank - 1) * 128])

    def update_ports(self, ind, value):
        if ((ind == 0x3A and self.version == 1) or (ind == 0x40 and self.version == 0)) and self.enable_indicator:
            self.indicator_b1 = value
        elif ind == 0x3B and self.enable_indicator and self.version == 1:
            self.indicator_b2 = value
        elif (ind == 0x3E and self.version == 1) or (ind == 0x3F and self.version == 0):
            if self.version == 1:
                if value & 16 > 0:#подключение дисплея
                    if value & 32 > 0:
                        self.enable_display = 2
                    else:
                        self.enable_display = 1
                else:
                    self.enable_display = 0
                #
                if value & 4 > 0:#подключение индикатора
                    if value & 8 > 0:
                        self.enable_indicator = 2
                    else:
                        self.enable_indicator = 1
                else:
                    self.enable_indicator = 0
                #
                self.enable_console = value % 2#подключение консоли
            elif self.version == 0:
                self.enable_display = 0
                self.enable_indicator = 0
                self.enable_console = 0
                if value == 0x80:
                    self.enable_display = 1
                elif value == 0x40:
                    self.enable_console = 1
                elif value == 0x10:
                    self.enable_indicator = 1
        elif ind == 0x3C and self.enable_console and self.version == 1:
            self.bell = not self.bell
            if value >= 32 and value != 0x98:
                self.console[-1][self.console_index] = self.font[value]
                #
                if value != 127:
                    self.console_index += 1
                    #
                    if self.console_index == self.console_w:
                        self.console_index = 0
                        self.console = self.console[1:]
                        self.console.append([self.font[0] for i in range(self.console_w)])
            elif value == 0x07:
                if self.bell == 1:
                    sound.play()
            elif value == 0x08:
                if self.console_index > 0:
                    self.console_index -= 1
                    self.console[-1][self.console_index] = self.font[0]
            elif value == 0x09:
                self.console_index = min(self.console_w - 1, (self.console_index + 4) // 4 * 4)
            elif value == 0x0A:
                self.console_index = 0
                self.console = self.console[1:]
                self.console.append([self.font[0] for i in range(self.console_w)])
            elif value == 0x0D:
                self.console_index = 0
            elif value == 0x0C:
                self.console_index = 0
                self.console = [[self.font[0] for x in range(self.console_w)] for y in range(self.console_h)]  # консоль
            elif value == 0x11:
                self.console_index = max(0, self.console_index - 1)
            elif value == 0x13:
                self.console_index = min(self.console_w - 1, self.console_index + 1)
        elif ind == 0x3D and self.version == 1:
            self.console_buffer.append(value)
            if len(self.console_buffer) == 6:
                if self.enable_console:
                    self.console[-1][self.console_index] = generate_symbol(self.console_buffer, scale=self.console_scale)
                    self.console_index += 1
                    #
                    if self.console_index == self.console_w:
                        self.console_index = 0
                        self.console = self.console[1:]
                        self.console.append([self.font[0] for i in range(self.console_w)])
                #
                self.console_buffer = []
        elif ind == 0x40 and self.enable_console and self.version == 0:
            if value >= 32 and value != 0x98 and value != 0x80:
                for i in range(self.console_h):
                    if i > 0:
                        self.console[i - 1][-1] = self.console[i][0]
                    self.console[i] = self.console[i][1:] + [self.font[0]]
                self.console[-1][-1] = self.font[value]
        elif 0x40 <= ind <= 0x7F and self.enable_display:
            self.write_display(value, ind)

    def write_display(self, byte, ind):
        c = 0#red
        if self.enable_display == 0:
            return
        if self.enable_display == 1 and ind >= 0x60:
            return
        if ind >= 0x60:
            c = 1
            ind -= 0x60
        else:
            ind -= 0x40
        for i in range(8):
            x = (ind % 2) * 8 + i
            y = ind // 2
            if self.enable_display == 2:
                self.colors[x][y][c] = int(byte & (2 ** (7 - i)) > 0)
                self.update_colors[x][y] = 1
            else:
                self.colors[x][y][0] = int(byte & (2 ** (7 - i)) > 0)
                self.colors[x][y][1] = int(byte & (2 ** (7 - i)) > 0)
                self.update_colors[x][y] = 1

    #
    #ОБНОВЛЕНИЕ
    #

    def draw(self, screen):
        self.update_display()
        #
        pygame.draw.rect(screen, (0, 0, 0), ((W * 0.75 - 258 + 150, H / 2 - 258, 516, 516)))
        screen.blit(self.display, (W * 0.75 - 256 + 150, H / 2 - 256))
        #
        indicator = self.indicator_b1 + self.indicator_b2 * 256
        if self.enable_indicator == 2 and indicator > 32767:
            indicator -= 65536
        render_text(str(indicator), (W * 0.75 - 256 + 150, H / 2 + 260), screen, font=font80, color=(255, 0, 0))
        #
        if self.toggle_keys:
            txt = "TOGGLED KEY: "
            if self.toggle_key != 0:
                if self.toggle_key == 32:
                    txt += "SPACE"
                elif self.toggle_key == 0x0A:
                    txt += "ENTER"
                elif self.toggle_key == 0x08:
                    txt += "BACKSPACE"
                elif self.toggle_key == 0x09:
                    txt += "TAB"
                elif self.toggle_key == 127:
                    txt += "DELETE"
                elif self.toggle_key == 0x11:
                    txt += "LEFT"
                elif self.toggle_key == 0x12:
                    txt += "UP"
                elif self.toggle_key == 0x13:
                    txt += "RIGHT"
                elif self.toggle_key == 0x14:
                    txt += "DOWN"
                else:
                    txt += bytes([self.toggle_key]).decode("cp1251")
            render_text(txt, (W * 0.75 - 256 + 150, H / 2 + 340), screen, font=font32, color=(0, 0, 0))
        #
        console_pos = (300 + (W * 0.75 - 106 - 300) / 2 - self.console_w * 6 * self.console_scale / 2, H / 2 - self.console_h * 8 * self.console_scale / 2)
        pygame.draw.rect(screen, (0, 0, 0), (
            console_pos[0] - 2,
            console_pos[1] - 2,
            self.console_w * 6 * self.console_scale + 4,
            (self.console_h * 8 + 2) * self.console_scale + 4)
        )
        pygame.draw.rect(screen, (255, 255, 255), (
            console_pos[0],
            console_pos[1] + 8 * self.console_scale * self.console_h,
            self.console_w * 6 * self.console_scale,
            2 * self.console_scale)
        )
        pygame.draw.rect(screen, (0, 0, 0),(
            console_pos[0] + self.console_index * 6 * self.console_scale,
            console_pos[1] + 8 * self.console_scale * self.console_h, 6 * self.console_scale, self.console_scale)
        )
        for x in range(self.console_w):
            for y in range(self.console_h):
                screen.blit(self.console[y][x], (
                    console_pos[0] + x * 6 * self.console_scale,
                    console_pos[1] + y * 8 * self.console_scale)
                )

    def update_display(self):#обновить текстуру дисплея
        for x in range(16):
            for y in range(16):
                if self.update_colors[x][y]:
                    if self.colors[x][y][0] == 0 and self.colors[x][y][1] == 0:
                        pygame.draw.rect(self.display, (255, 255, 255), (x * 32, y * 32, 32, 32))
                    elif self.colors[x][y][0] == 1 and self.colors[x][y][1] == 0:
                        pygame.draw.rect(self.display, (255, 0, 0), (x * 32, y * 32, 32, 32))
                    elif self.colors[x][y][0] == 0 and self.colors[x][y][1] == 1:
                        pygame.draw.rect(self.display, (76, 128, 255), (x * 32, y * 32, 32, 32))
                    elif self.colors[x][y][0] == 1 and self.colors[x][y][1] == 1:
                        pygame.draw.rect(self.display, (165, 64, 128), (x * 32, y * 32, 32, 32))
                    self.update_colors[x][y] = 0

    def update(self, events, fps):#обработка команд
        b = 0
        one_step = 0
        key = 0
        keyup = 0
        mods = pygame.key.get_mods()
        for event in events:
            if event.type == pygame.KEYDOWN:
                if not mods & pygame.KMOD_CTRL:
                    if event.key == pygame.K_F1:
                        self.pause = not self.pause
                    if event.key == pygame.K_F3:
                        one_step = 1
                    if event.key == pygame.K_F4:
                        b = 1
                        self.breakpoint = 0
                    #
                    if event.key != pygame.K_ESCAPE:
                        try:
                            key = int.from_bytes(event.unicode.encode("cp1251"))
                        except:
                            pass
                        if event.key == pygame.K_LEFT:
                            key = 0x11
                        elif event.key == pygame.K_UP:
                            key = 0x12
                        elif event.key == pygame.K_RIGHT:
                            key = 0x13
                        elif event.key == pygame.K_DOWN:
                            key = 0x14
                        elif event.key == pygame.K_RETURN:
                            key = 0x0A
                        elif event.key == pygame.K_TAB:
                            key = 0x09
                        if event.key == pygame.K_BACKSPACE:
                            key = 0x08
                else:
                    if event.key == pygame.K_MINUS:
                        self.speed = int(self.speed / 2)
                    if event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                        self.speed = min(self.speed * 2, 10000000)
                    if event.key == pygame.K_s:
                        filename = crossfiledialog.save_file(start_dir=os.path.abspath("files/saves/"), filter=["*.dat"])
                        if filename != None:
                            self.save_state(filename + ".dat")
                    if event.key == pygame.K_l:
                        filename = crossfiledialog.open_file(start_dir=os.path.abspath("files/saves/"), filter=["*.dat"])
                        if filename != None:
                            self.load_state(filename)
            if event.type == pygame.KEYUP:
                try:
                    keyup = int.from_bytes(event.unicode.encode("cp1251"))
                except:
                    pass
                if event.key == pygame.K_LEFT:
                    keyup = 0x11
                elif event.key == pygame.K_UP:
                    keyup = 0x12
                elif event.key == pygame.K_RIGHT:
                    keyup = 0x13
                elif event.key == pygame.K_DOWN:
                    keyup = 0x14
                elif event.key == pygame.K_RETURN:
                    keyup = 0x0A
                elif event.key == pygame.K_TAB:
                    keyup = 0x09
                if event.key == pygame.K_BACKSPACE:
                    keyup = 0x08
        #
        if not self.toggle_keys:
            if key != 0:
                self.memory[0x3E] = key
            self.toggle_key = 0
        else:
            if self.toggle_key == 0:
                self.toggle_key = key
            if self.toggle_key == keyup:
                self.toggle_key = 0
        #
        #
        #
        counter = 0
        if not self.pause or one_step:
            #
            old_ticks = self.tick_count
            if fps > 0.05:
                self.tick_count += self.speed / fps
                speed = min(int(self.tick_count) - int(old_ticks), 50000)
            else:
                speed = 0
            #
            for i in range(speed if one_step == 0 else 1):
                if self.toggle_keys and self.toggle_key != 0:
                    self.memory[0x3E] = self.toggle_key
                #
                counter += 1
                self.tick_count += 1
                #
                opcode = self.read(self.index)
                if not self.stop and not self.breakpoint:
                    self.opers_types_count[opcode] += 1
                    self.opers_count += 1
                oper = self.read((self.index + 1) % 256)
                hor = opcode & 0x0F#колонки в таблице опкодов
                vert = (opcode & 0xF0) >> 4#строки в таблице опкодов
                #
                if self.version == 0:
                    X = hor % 4
                    Y = hor // 4
                    F = hor % 4
                    #
                    r1 = A if hor % 8 < 4 else X
                    r2 = X if hor % 8 < 4 else A
                    if 0x00 <= opcode <= 0x07:#mov
                        if r1 == r2:
                            self.reg[r1] = self.mov(0)
                        else:
                            self.reg[r1] = self.mov(self.reg[r2])
                    elif 0x08 <= opcode <= 0x0F:#and
                        if r1 == r2:
                            self.reg[r1] = self.f_and(self.reg[r1], 0)
                        else:
                            self.reg[r1] = self.f_and(self.reg[r1], self.reg[r2])
                    elif 0x10 <= opcode <= 0x17:#or
                        if r1 == r2:
                            self.f_or(self.reg[r1], 0)
                        else:
                            self.reg[r1] = self.f_or(self.reg[r1], self.reg[r2])
                    elif 0x18 <= opcode <= 0x1F:#xor
                        if r1 == r2:
                            self.f_xor(self.reg[r1], 0)
                        else:
                            self.reg[r1] = self.f_xor(self.reg[r1], self.reg[r2])
                    elif 0x20 <= opcode <= 0x27:#add
                        if r1 == r2:
                            self.reg[r1] = self.add(self.reg[r1], 0)
                        else:
                            self.reg[r1] = self.add(self.reg[r1], self.reg[r2])
                    elif 0x28 <= opcode <= 0x2F:#adc
                        if r1 == r2:
                            self.reg[r1] = self.adc(self.reg[r1], 0)
                        else:
                            self.reg[r1] = self.adc(self.reg[r1], self.reg[r2])
                    elif 0x30 <= opcode <= 0x37:#sub
                        if r1 == r2:
                            self.reg[r1] = self.sub(self.reg[r1], 0)
                        else:
                            self.reg[r1] = self.sub(self.reg[r1], self.reg[r2])
                    elif 0x38 <= opcode <= 0x3F:#sbb
                        if r1 == r2:
                            self.reg[r1] = self.sbb(self.reg[r1], 0)
                        else:
                            self.reg[r1] = self.sbb(self.reg[r1], self.reg[r2])
                    elif 0x40 <= opcode <= 0x43:
                        self.reg[X] = self.f_not(self.reg[X])
                    elif 0x44 <= opcode <= 0x47:
                        self.reg[X] = self.neg(self.reg[X])
                    elif 0x48 <= opcode <= 0x4B:
                        self.reg[X] = self.inc(self.reg[X])
                    elif 0x4C <= opcode <= 0x4F:
                        self.reg[X] = self.dec(self.reg[X])
                    elif 0x50 <= opcode <= 0x53:
                        self.reg[X] = self.shl(self.reg[X])
                    elif 0x54 <= opcode <= 0x57:
                        self.reg[X] = self.shr(self.reg[X])
                    elif 0x58 <= opcode <= 0x5B:
                        self.reg[X] = self.sar(self.reg[X])
                    elif 0x5C <= opcode <= 0x5F:
                        self.reg[X] = self.exp(self.flags[c])
                    elif 0x60 <= opcode <= 0x63:
                        self.reg[X] = self.rcl(self.reg[X])
                    elif 0x64 <= opcode <= 0x67:
                        self.reg[X] = self.rcr(self.reg[X])
                    elif 0x80 <= opcode <= 0x87:
                        self.reg[X] = self.ld(oper)
                    elif 0x88 <= opcode <= 0x8F:
                        self.reg[X] = self.ldi(oper)
                    elif 0x90 <= opcode <= 0x9F:
                        self.reg[X] = self.ldx(self.reg[Y])
                    elif 0xA0 <= opcode <= 0xA7:
                        self.st(self.reg[X], oper)
                    elif 0xA8 <= opcode <= 0xAF:
                        self.reg[X] = rand(0, 255)
                        self.index = (self.index + 1) % 256
                    elif 0xB0 <= opcode <= 0xBF:
                        self.stx(self.reg[X], self.reg[Y])
                    elif 0xC0 <= opcode <= 0xCF:
                        self.jfx(self.flags[F], self.reg[Y])
                    elif 0xD0 <= opcode <= 0xDF:
                        self.jnfx(self.flags[F], self.reg[Y])
                    elif 0xE0 <= opcode <= 0xE3:
                        self.jf(self.flags[F], oper)
                    elif 0xE4 <= opcode <= 0xE7:
                        self.jnf(self.flags[F], oper)
                    elif 0xE8 <= opcode <= 0xEB:
                        self.jmp(oper)
                    elif 0xEC <= opcode <= 0xEF:#hlt
                        pass#stop
                        self.stop = 1
                    elif 0xF0 <= opcode <= 0xFF:
                        self.jmpx(self.reg[Y])
                    else:
                        self.index = (self.index + 1) % 256
                elif self.version == 1:#компьютер v2
                    #X и Y - не X и Y из документации. X - модуль по строкам таблицы(abcd abcd abcd abcd)
                    #Y - целочисленное деление по строкам таблицы(aaaa bbbb cccc dddd)
                    X = (opcode & 0x0F) % 4
                    Y = (opcode & 0x0F) // 4
                    F = (opcode & 0x0F) % 4#флаг
                    #
                    #счетчик увеличивается в функции операции на 1 или 2 в зависимости от наличия операнда
                    if opcode == 0x00:
                        self.index = (self.index + 1) % 256
                    elif opcode == 0x01:
                        pass#stop
                        self.stop = 1
                    elif opcode == 0x02:
                        if b:
                            self.index = (self.index + 1) % 256
                            b = 0
                            break
                        else:
                            self.breakpoint = 1
                    elif opcode == 0x03:
                        self.jmp(oper)
                    elif 0x04 <= opcode <= 0x07:
                        self.jmpx(self.reg[X])
                    elif 0x08 <= opcode <= 0x0B:
                        self.jf(self.flags[F], oper)
                    elif 0x0C <= opcode <= 0x0F:
                        self.jnf(self.flags[F], oper)
                    elif 0x10 <= opcode <= 0x1F:
                        self.jfx(self.flags[F], self.reg[Y])
                    elif 0x20 <= opcode <= 0x2F:
                        self.jnfx(self.flags[F], self.reg[Y])
                    elif 0x30 <= opcode <= 0x3F:
                        if hor % 5 == 0:
                            self.st(self.reg[X], oper)
                        else:
                            self.stx(self.reg[X], self.reg[Y])
                    elif 0x40 <= opcode <= 0x4F:
                        self.reg[X] = self.ldx(self.reg[Y])
                    elif 0x50 <= opcode <= 0x53:
                        self.reg[X] = self.ld(oper)
                    elif 0x54 <= opcode <= 0x57:
                        self.reg[X] = self.ldi(oper)
                    elif 0x60 <= opcode <= 0xDF or 0xF0 <= opcode <= 0xFF:
                        if hor % 5 == 0:
                            if vert == 6:
                                self.reg[X] = self.inc(self.reg[X])
                            elif vert == 7:
                                self.reg[X] = self.dec(self.reg[X])
                            elif vert == 8:
                                self.reg[X] = self.f_not(self.reg[X])
                            elif vert == 9:
                                self.reg[X] = self.neg(self.reg[X])
                            elif vert == 10:
                                self.reg[X] = self.clr()
                            elif vert == 11:
                                self.test(self.reg[X])
                            elif vert == 12:
                                self.reg[X] = self.rcl(self.reg[X])
                            elif vert == 13:
                                self.reg[X] = self.rcr(self.reg[X])
                        else:
                            if vert == 6:
                                self.reg[X] = self.add(self.reg[X], self.reg[Y])
                            elif vert == 7:
                                self.reg[X] = self.sub(self.reg[X], self.reg[Y])
                            elif vert == 8:
                                self.reg[X] = self.adc(self.reg[X], self.reg[Y])
                            elif vert == 9:
                                self.reg[X] = self.sbb(self.reg[X], self.reg[Y])
                            elif vert == 10:
                                self.reg[X] = self.mov(self.reg[Y])
                            elif vert == 11:
                                self.reg[X] = self.f_and(self.reg[X], self.reg[Y])
                            elif vert == 12:
                                self.reg[X] = self.f_or(self.reg[X], self.reg[Y])
                            elif vert == 13:
                                self.reg[X] = self.f_xor(self.reg[X], self.reg[Y])
                            elif vert == 15:
                                self.cmp(self.reg[X], self.reg[Y])
                        #
                    elif 0xE0 <= opcode <= 0xE3:
                        self.reg[X] = self.shl(self.reg[X])
                    elif 0xE4 <= opcode <= 0xE7:
                        self.reg[X] = self.shr(self.reg[X])
                    elif 0xE8 <= opcode <= 0xEB:
                        self.reg[X] = self.sar(self.reg[X])
                    elif 0xEC <= opcode <= 0xEF:
                        self.reg[X] = self.rnd()
                    else:
                        self.index = (self.index + 1) % 256
        return(counter)#возвращает количество пройденных шагов

    #
    #ПРЕСЕТЫ ОПЕРАЦИЙ
    #

    #управляющие инструкции
    def ld(self, oper):#возвращает значение по адресу oper из памяти
        self.index = (self.index + 2) % 256
        return(self.read(oper))

    def ldx(self, Y):
        self.index = (self.index + 1) % 256
        return(self.read(Y))

    def ldi(self, oper):#возвращает операнд
        self.index = (self.index + 2) % 256
        return(oper)

    def st(self, X, oper):
        self.index = (self.index + 2) % 256
        self.write(oper, X)

    def stx(self, X, Y):
        self.index = (self.index + 1) % 256
        self.write(Y, X)

    def jmp(self, oper):
        self.index = oper

    def jmpx(self, X):
        self.index = X

    def jf(self, F, oper):
        if F:
            self.index = oper
        else:
            self.index = (self.index + 2) % 256

    def jnf(self, F, oper):
        if not F:
            self.index = oper
        else:
            self.index = (self.index + 2) % 256

    def jfx(self, F, X):
        if F:
            self.index = X
        else:
            self.index = (self.index + 1) % 256

    def jnfx(self, F, X):
        if not F:
            self.index = X
        else:
            self.index = (self.index + 1) % 256

    #вычислительные инструкции
    def clr(self):
        self.index = (self.index + 1) % 256
        return(0)

    def mov(self, Y):
        self.index = (self.index + 1) % 256
        return(Y)

    def f_and(self, X, Y):
        out = X & Y
        self.flags[z] = out == 0
        self.flags[s] = out > 127
        self.index = (self.index + 1) % 256
        return(out)

    def f_or(self, X, Y):
        out = X | Y
        self.flags[z] = out == 0
        self.flags[s] = out > 127
        self.index = (self.index + 1) % 256
        return(out)

    def f_xor(self, X, Y):
        out = X ^ Y
        self.flags[z] = out == 0
        self.flags[s] = out > 127
        self.index = (self.index + 1) % 256
        return(out)

    def add(self, X, Y):
        out = X + Y
        self.flags[z] = out % 256 == 0
        self.flags[s] = out % 256 > 127
        self.flags[c] = out > 255 or out < 0
        self.flags[o] = not (-128 <= (to_signed(X) + to_signed(Y)) <= 127)
        self.index = (self.index + 1) % 256
        return(out % 256)

    def adc(self, X, Y):
        out = X + Y + self.flags[c]
        self.flags[z] = out % 256 == 0
        self.flags[s] = out % 256 > 127
        self.flags[c] = out > 255 or out < 0
        self.flags[o] = not (-128 <= (to_signed(X) + to_signed(Y) + self.flags[c]) <= 127)
        self.index = (self.index + 1) % 256
        return(out % 256)

    def sub(self, X, Y):
        out = X - Y
        self.flags[z] = out % 256 == 0
        self.flags[s] = out % 256 > 127
        self.flags[c] = out < 0
        self.flags[o] = not (-128 <= (to_signed(X) - to_signed(Y)) <= 127)
        self.index = (self.index + 1) % 256
        return(out % 256)

    def sbb(self, X, Y):
        out = X - Y - self.flags[c]
        self.flags[z] = out % 256 == 0
        self.flags[s] = out % 256 > 127
        self.flags[c] = out < 0
        self.flags[o] = not (-128 <= (to_signed(X) - to_signed(Y) - self.flags[c]) <= 127)
        self.index = (self.index + 1) % 256
        return(out % 256)

    def cmp(self, X, Y):
        out = X - Y
        self.flags[z] = out % 256 == 0
        self.flags[o] = not (-128 <= (to_signed(X) - to_signed(Y)) <= 127)
        self.flags[s] = (out % 256 > 127) ^ self.flags[o]
        self.flags[c] = out < 0
        self.index = (self.index + 1) % 256

    def test(self, X):
        self.flags[z] = X == 0
        self.flags[s] = X > 127
        self.index = (self.index + 1) % 256
        return(X)

    def inc(self, X):
        out = X + 1
        self.flags[z] = out % 256 == 0
        self.flags[s] = out % 256 > 127
        self.index = (self.index + 1) % 256
        return(out % 256)

    def dec(self, X):
        out = X - 1
        self.flags[z] = out % 256 == 0
        self.flags[s] = out % 256 > 127
        self.index = (self.index + 1) % 256
        return(out % 256)

    def exp(self, F):
        out = F * 255
        self.flags[z] = out == 0
        self.flags[s] = out > 127
        return(out)

    def f_not(self, X):
        out = ~X & 0xFF
        self.flags[z] = out == 0
        self.flags[s] = out % 256 > 127
        self.index = (self.index + 1) % 256
        return(out)

    def neg(self, X):
        out = 0 - X
        self.flags[z] = out % 256 == 0
        self.flags[s] = out % 256 > 127
        self.flags[c] = out < 0
        self.flags[o] = not (-128 <= (0 - to_signed(X)) <= 127)
        self.index = (self.index + 1) % 256
        return(out % 256)

    def rnd(self):
        out = rand(0, 255)
        self.flags[z] = out == 0
        self.flags[s] = out % 256 > 127
        self.index = (self.index + 1) % 256
        return(out)

    def shl(self, X):
        out = X << 1
        self.flags[z] = out == 0
        self.flags[s] = out % 256 > 127
        self.flags[c] = out > 255 or out < 0
        self.index = (self.index + 1) % 256
        return(out % 256)

    def shr(self, X):
        new_c = X & 1
        out = X >> 1
        self.flags[z] = out == 0
        self.flags[s] = out > 127
        self.flags[c] = new_c
        self.index = (self.index + 1) % 256
        return(out % 256)

    def sar(self, X):
        new_c = X & 1
        left = X & 0x80
        out = (X >> 1) | left
        self.flags[z] = out == 0
        self.flags[s] = out > 127
        self.flags[c] = new_c
        self.index = (self.index + 1) % 256
        return(out % 256)

    def rcl(self, X):
        out = (X << 1) | self.flags[c]
        self.flags[z] = out == 0
        self.flags[s] = out % 256 > 127
        self.flags[c] = out > 255 or out < 0
        self.index = (self.index + 1) % 256
        return(out % 256)

    def rcr(self, X):
        new_c = X & 1
        out = (X >> 1) | (self.flags[c] * 0x80)
        self.flags[z] = out == 0
        self.flags[s] = out > 127
        self.flags[c] = new_c
        self.index = (self.index + 1) % 256
        return(out % 256)