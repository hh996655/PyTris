#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
俄罗斯方块 (Tetris) - 修复版
修复了按键无法使用和界面文字乱码的问题
"""

import pygame
import random
import sys

# 游戏配置常量
SCREEN_WIDTH = 480
SCREEN_HEIGHT = 600
BLOCK_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20

# 颜色定义 (R, G, B)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
CYAN = (0, 255, 255)
YELLOW = (255, 255, 0)
MAGENTA = (255, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
ORANGE = (255, 165, 0)
DARK_GRAY = (40, 40, 40)

# 方块类型定义
# 每种方块包含4个方向的旋转状态
TETROMINOS = {
    'I': {
        'shape': [[1, 1, 1, 1]],
        'color': CYAN
    },
    'O': {
        'shape': [[1, 1], [1, 1]],
        'color': YELLOW
    },
    'T': {
        'shape': [[0, 1, 0], [1, 1, 1]],
        'color': MAGENTA
    },
    'S': {
        'shape': [[0, 1, 1], [1, 1, 0]],
        'color': GREEN
    },
    'Z': {
        'shape': [[1, 1, 0], [0, 1, 1]],
        'color': RED
    },
    'J': {
        'shape': [[1, 0, 0], [1, 1, 1]],
        'color': BLUE
    },
    'L': {
        'shape': [[0, 0, 1], [1, 1, 1]],
        'color': ORANGE
    }
}

class Tetromino:
    """单个方块对象"""

    def __init__(self, x, y):
        """初始化方块"""
        self.x = x
        self.y = y
        self.type = random.choice(list(TETROMINOS.keys()))
        self.shape = [row.copy() for row in TETROMINOS[self.type]['shape']]
        self.color = TETROMINOS[self.type]['color']
        self.rotation = 0

    def rotate(self):
        """顺时针旋转方块"""
        # 旋转形状
        rotated = list(zip(*self.shape[::-1]))
        # 转换为列表
        self.shape = [list(row) for row in rotated]
        self.rotation = (self.rotation + 1) % 4

    def rotate_counterclockwise(self):
        """逆时针旋转方块"""
        # 逆时针旋转形状
        rotated = list(zip(*self.shape))[::-1]
        # 转换为列表
        self.shape = [list(row) for row in rotated]
        self.rotation = (self.rotation - 1) % 4

    def get_bounding_box(self):
        """获取方块的边界框"""
        min_x = float('inf')
        max_x = -float('inf')
        min_y = float('inf')
        max_y = -float('inf')

        for y, row in enumerate(self.shape):
            for x, cell in enumerate(row):
                if cell:
                    min_x = min(min_x, x)
                    max_x = max(max_x, x)
                    min_y = min(min_y, y)
                    max_y = max(max_y, y)

        return (min_x, min_y, max_x, max_y)

class TetrisGame:
    """俄罗斯方块游戏主类"""

    def __init__(self):
        """初始化游戏"""
        pygame.init()

        # 初始化屏幕
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Tetris - 俄罗斯方块')

        # 初始化时钟
        self.clock = pygame.time.Clock()

        # 游戏状态
        self.game_over = False
        self.paused = False

        # 游戏网格 (GRID_HEIGHT 行, GRID_WIDTH 列)
        # 0 表示空, 非0表示已放置的方块颜色
        self.grid = [[BLACK for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]

        # 当前方块
        self.current_piece = None
        # 下一个方块
        self.next_piece = None

        # 分数和等级
        self.score = 0
        self.lines = 0
        self.level = 1

        # 下落计时器
        self.drop_timer = 0
        # 基础下落间隔 (毫秒)
        self.drop_interval = 1000

        # 按键重复计时器
        self.key_timer = 0
        self.key_repeat_interval = 100

        # 当前按下的键
        self.keys_pressed = {}

        # 初始化字体 - 尝试加载系统中文字体
        self.font = self.load_font()
        self.large_font = pygame.font.Font(None, 72)

        # 生成第一个方块
        self.spawn_piece()

        # 游戏状态标志
        self.game_started = False

    def load_font(self):
        """加载字体，优先尝试中文字体"""
        # 常见的中文字体名称
        chinese_fonts = [
            "Microsoft YaHei",
            "SimHei",
            "KaiTi",
            "FangSong",
            "SimSun",
            "Arial Unicode MS",
            "WenQuanYi Micro Hei",
        ]

        for font_name in chinese_fonts:
            try:
                return pygame.font.SysFont(font_name, 24)
            except Exception:
                continue

        # 如果没有找到中文字体，使用默认字体
        return pygame.font.Font(None, 24)

    def spawn_piece(self):
        """生成新的方块"""
        # 如果没有下一个方块, 先生成一个
        if not self.next_piece:
            self.next_piece = Tetromino(GRID_WIDTH // 2, 0)

        # 将下一个方块设为当前方块
        self.current_piece = self.next_piece
        # 重新生成下一个方块
        self.next_piece = Tetromino(GRID_WIDTH // 2, 0)

        # 检查游戏结束条件: 新生成的方块是否与已有方块重叠
        if self.check_collision(self.current_piece, 0, 0):
            self.game_over = True

    def check_collision(self, piece, offset_x, offset_y):
        """检查方块是否与边界或已有方块碰撞"""
        for y, row in enumerate(piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    # 计算实际位置
                    new_x = piece.x + x + offset_x
                    new_y = piece.y + y + offset_y

                    # 检查边界碰撞
                    if new_x < 0 or new_x >= GRID_WIDTH:
                        return True
                    if new_y >= GRID_HEIGHT:
                        return True

                    # 检查与已有方块的碰撞 (忽略y < 0的情况)
                    if new_y >= 0 and self.grid[new_y][new_x] != BLACK:
                        return True

        return False

    def move(self, dx, dy):
        """移动方块"""
        if self.game_over or self.paused:
            return False

        if not self.check_collision(self.current_piece, dx, dy):
            self.current_piece.x += dx
            self.current_piece.y += dy
            return True

        return False

    def hard_drop(self):
        """硬降: 直接将方块落到最底部"""
        if self.game_over or self.paused:
            return

        # 找到最大可能的下落距离
        dy = 0
        while not self.check_collision(self.current_piece, 0, dy + 1):
            dy += 1

        if dy > 0:
            self.current_piece.y += dy
            # 增加分数 (每格1分)
            self.score += dy

    def rotate(self, clockwise=True):
        """旋转方块"""
        if self.game_over or self.paused:
            return

        # 保存当前状态
        original_shape = [row.copy() for row in self.current_piece.shape]
        original_x = self.current_piece.x
        original_y = self.current_piece.y

        # 旋转
        if clockwise:
            self.current_piece.rotate()
        else:
            self.current_piece.rotate_counterclockwise()

        # 墙壁踢 (Wall Kick) 处理 - 尝试调整位置以避免碰撞
        # 对于I型方块使用不同的踢墙规则
        if self.current_piece.type == 'I':
            kicks = [(0, 0), (-2, 0), (1, 0), (-2, -1), (1, 2)]
        else:
            kicks = [(0, 0), (-1, 0), (1, 0), (0, -1), (-1, -1), (1, -1)]

        for dx, dy in kicks:
            if not self.check_collision(self.current_piece, dx, dy):
                self.current_piece.x += dx
                self.current_piece.y += dy
                return

        # 如果所有踢墙尝试都失败, 恢复原状
        self.current_piece.shape = original_shape
        self.current_piece.x = original_x
        self.current_piece.y = original_y

    def lock_piece(self):
        """锁定方块到网格中"""
        for y, row in enumerate(self.current_piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    grid_y = self.current_piece.y + y
                    grid_x = self.current_piece.x + x
                    if grid_y >= 0 and grid_y < GRID_HEIGHT:
                        self.grid[grid_y][grid_x] = self.current_piece.color

    def clear_lines(self):
        """消除已满的行"""
        lines_to_clear = []

        # 检查哪些行已满
        for y in range(GRID_HEIGHT):
            if all(cell != BLACK for cell in self.grid[y]):
                lines_to_clear.append(y)

        # 如果有满行, 消除它们
        if lines_to_clear:
            # 根据消除的行数增加分数
            lines_cleared = len(lines_to_clear)
            if lines_cleared == 1:
                self.score += 100 * self.level
            elif lines_cleared == 2:
                self.score += 300 * self.level
            elif lines_cleared == 3:
                self.score += 500 * self.level
            elif lines_cleared == 4:
                self.score += 800 * self.level

            self.lines += lines_cleared

            # 每10行提升一级
            new_level = self.lines // 10 + 1
            if new_level > self.level:
                self.level = new_level
                # 提升等级后加快下落速度 (最小间隔为100毫秒)
                self.drop_interval = max(100, 1000 - (self.level - 1) * 100)

            # 从网格中移除满行, 并在顶部添加新行
            for y in reversed(lines_to_clear):
                del self.grid[y]
                self.grid.insert(0, [BLACK for _ in range(GRID_WIDTH)])

    def reset_game(self):
        """重置游戏"""
        self.game_over = False
        self.grid = [[BLACK for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.score = 0
        self.lines = 0
        self.level = 1
        self.drop_interval = 1000
        self.next_piece = None
        self.spawn_piece()
        self.game_started = True

    def draw_grid(self):
        """绘制游戏网格"""
        # 绘制背景
        self.screen.fill(BLACK)

        # 绘制已锁定的方块
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                color = self.grid[y][x]
                if color != BLACK:
                    pygame.draw.rect(
                        self.screen,
                        color,
                        (
                            x * BLOCK_SIZE,
                            y * BLOCK_SIZE,
                            BLOCK_SIZE - 1,
                            BLOCK_SIZE - 1
                        )
                    )

        # 绘制当前下落的方块
        if self.current_piece and not self.game_over:
            for y, row in enumerate(self.current_piece.shape):
                for x, cell in enumerate(row):
                    if cell:
                        draw_x = (self.current_piece.x + x) * BLOCK_SIZE
                        draw_y = (self.current_piece.y + y) * BLOCK_SIZE
                        pygame.draw.rect(
                            self.screen,
                            self.current_piece.color,
                            (draw_x, draw_y, BLOCK_SIZE - 1, BLOCK_SIZE - 1)
                        )

        # 绘制网格线
        for x in range(GRID_WIDTH + 1):
            pygame.draw.line(
                self.screen,
                GRAY,
                (x * BLOCK_SIZE, 0),
                (x * BLOCK_SIZE, GRID_HEIGHT * BLOCK_SIZE)
            )

        for y in range(GRID_HEIGHT + 1):
            pygame.draw.line(
                self.screen,
                GRAY,
                (0, y * BLOCK_SIZE),
                (GRID_WIDTH * BLOCK_SIZE, y * BLOCK_SIZE)
            )

    def draw_ui(self):
        """绘制用户界面"""
        # 右侧面板背景
        right_panel_x = GRID_WIDTH * BLOCK_SIZE
        right_panel_width = SCREEN_WIDTH - right_panel_x
        pygame.draw.rect(
            self.screen,
            DARK_GRAY,
            (right_panel_x, 0, right_panel_width, SCREEN_HEIGHT)
        )

        # 显示分数
        score_text = self.font.render(f'Score: {self.score}', True, WHITE)
        self.screen.blit(score_text, (right_panel_x + 10, 10))

        # 显示等级
        level_text = self.font.render(f'Level: {self.level}', True, WHITE)
        self.screen.blit(level_text, (right_panel_x + 10, 40))

        # 显示消除行数
        lines_text = self.font.render(f'Lines: {self.lines}', True, WHITE)
        self.screen.blit(lines_text, (right_panel_x + 10, 70))

        # 显示下一个方块标题
        next_text = self.font.render('Next:', True, WHITE)
        self.screen.blit(next_text, (right_panel_x + 10, 120))

        # 显示下一个方块
        if self.next_piece:
            piece = self.next_piece
            # 计算中心位置
            panel_center_x = right_panel_x + right_panel_width // 2
            # 获取方块的边界框
            min_x, min_y, max_x, max_y = piece.get_bounding_box()
            piece_width = (max_x - min_x + 1) * BLOCK_SIZE
            piece_height = (max_y - min_y + 1) * BLOCK_SIZE

            start_x = panel_center_x - piece_width // 2
            start_y = 150

            for y, row in enumerate(piece.shape):
                for x, cell in enumerate(row):
                    if cell:
                        draw_x = start_x + x * (BLOCK_SIZE // 2)
                        draw_y = start_y + y * (BLOCK_SIZE // 2)
                        pygame.draw.rect(
                            self.screen,
                            piece.color,
                            (draw_x, draw_y, (BLOCK_SIZE // 2) - 1, (BLOCK_SIZE // 2) - 1)
                        )

        # 显示游戏控制说明
        controls_text = self.font.render('Controls:', True, WHITE)
        self.screen.blit(controls_text, (right_panel_x + 10, 280))

        control_keys = [
            '← →: Move',
            '↓: Speed up',
            'Z: Rotate CCW',
            'X: Rotate CW',
            'Space: Hard Drop',
            'R: Restart'
        ]

        for i, key_text in enumerate(control_keys):
            text = self.font.render(key_text, True, WHITE)
            self.screen.blit(text, (right_panel_x + 10, 310 + i * 25))

        # 显示开始提示
        if not self.game_started and not self.game_over:
            start_text = self.font.render('Press SPACE to start', True, (0, 255, 0))
            start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(start_text, start_rect)

    def draw_game_over(self):
        """绘制游戏结束界面"""
        # 半透明覆盖层
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        # 游戏结束文字
        game_over_text = self.large_font.render('GAME OVER', True, (255, 0, 0))
        text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(game_over_text, text_rect)

        # 重新开始提示
        restart_text = self.font.render('Press R to restart', True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(restart_text, restart_rect)

        # 最终得分
        final_score_text = self.font.render(f'Final Score: {self.score}', True, YELLOW)
        final_score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        self.screen.blit(final_score_text, final_score_rect)

    def handle_input(self):
        """处理用户输入"""
        current_time = pygame.time.get_ticks()

        # 获取当前按下的键
        keys = pygame.key.get_pressed()

        # 处理单次按键事件
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                if not self.game_started:
                    if event.key == pygame.K_SPACE:
                        self.reset_game()
                else:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_SPACE:
                        self.hard_drop()

        # 处理持续按键（移动和旋转）
        if self.game_started and not self.game_over:
            # 左右移动
            if keys[pygame.K_LEFT]:
                if current_time - self.key_timer > self.key_repeat_interval:
                    self.move(-1, 0)
                    self.key_timer = current_time
            elif keys[pygame.K_RIGHT]:
                if current_time - self.key_timer > self.key_repeat_interval:
                    self.move(1, 0)
                    self.key_timer = current_time
            # 加速下落
            elif keys[pygame.K_DOWN]:
                if current_time - self.key_timer > self.key_repeat_interval:
                    if self.move(0, 1):
                        self.score += 1
                    self.key_timer = current_time
            # 旋转
            elif keys[pygame.K_z]:
                if current_time - self.key_timer > self.key_repeat_interval:
                    self.rotate(clockwise=False)
                    self.key_timer = current_time
            elif keys[pygame.K_x]:
                if current_time - self.key_timer > self.key_repeat_interval:
                    self.rotate(clockwise=True)
                    self.key_timer = current_time

    def run(self):
        """游戏主循环"""
        while True:
            # 处理输入
            self.handle_input()

            # 游戏主逻辑 (仅当游戏已开始且未结束时执行)
            if self.game_started and not self.game_over:
                # 处理自动下落
                current_time = pygame.time.get_ticks()
                if current_time - self.drop_timer > self.drop_interval:
                    # 尝试下落
                    if not self.move(0, 1):
                        # 无法下落, 锁定方块
                        self.lock_piece()
                        # 消除满行
                        self.clear_lines()
                        # 生成新方块
                        self.spawn_piece()
                    # 重置计时器
                    self.drop_timer = current_time

            # 绘制游戏
            self.draw_grid()
            self.draw_ui()

            # 如果游戏结束, 绘制游戏结束界面
            if self.game_over:
                self.draw_game_over()

            # 更新显示
            pygame.display.flip()

            # 控制游戏帧率
            self.clock.tick(60)

if __name__ == '__main__':
    game = TetrisGame()
    game.run()
