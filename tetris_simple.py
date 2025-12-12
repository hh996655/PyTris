#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
俄罗斯方块 - 最简化版本
修复了文字乱码和按键问题
"""

import pygame
import random
import sys

# 游戏配置
SCREEN_WIDTH = 300
SCREEN_HEIGHT = 600
BLOCK_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
COLORS = [
    (0, 255, 255),   # Cyan (I)
    (255, 255, 0),   # Yellow (O)
    (255, 0, 255),   # Magenta (T)
    (0, 255, 0),      # Green (S)
    (255, 0, 0),      # Red (Z)
    (0, 0, 255),      # Blue (J)
    (255, 165, 0)     # Orange (L)
]

# 方块形状定义
SHAPES = [
    [[1, 1, 1, 1]],          # I
    [[1, 1], [1, 1]],        # O
    [[0, 1, 0], [1, 1, 1]], # T
    [[0, 1, 1], [1, 1, 0]], # S
    [[1, 1, 0], [0, 1, 1]], # Z
    [[1, 0, 0], [1, 1, 1]], # J
    [[0, 0, 1], [1, 1, 1]]  # L
]

class Tetris:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Tetris')

        self.clock = pygame.time.Clock()
        self.grid = [[BLACK for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]

        # 当前方块
        self.current_shape = None
        self.current_color = None
        self.current_x = 0
        self.current_y = 0

        self.score = 0
        self.game_over = False
        self.drop_time = 0
        self.drop_speed = 500  # 毫秒

        self.spawn_piece()

    def spawn_piece(self):
        """生成新的方块"""
        index = random.randint(0, len(SHAPES)-1)
        self.current_shape = SHAPES[index]
        self.current_color = COLORS[index]
        self.current_x = GRID_WIDTH // 2 - len(self.current_shape[0]) // 2
        self.current_y = 0

        # 检查游戏结束
        if self.check_collision():
            self.game_over = True

    def check_collision(self):
        """检查碰撞"""
        for y, row in enumerate(self.current_shape):
            for x, cell in enumerate(row):
                if cell:
                    new_x = self.current_x + x
                    new_y = self.current_y + y

                    # 边界检查
                    if new_x < 0 or new_x >= GRID_WIDTH or new_y >= GRID_HEIGHT:
                        return True

                    # 方块碰撞检查
                    if new_y >= 0 and self.grid[new_y][new_x] != BLACK:
                        return True
        return False

    def move(self, dx, dy):
        """移动方块"""
        if self.game_over:
            return

        self.current_x += dx
        self.current_y += dy

        if self.check_collision():
            self.current_x -= dx
            self.current_y -= dy
            return False

        return True

    def rotate(self):
        """旋转方块"""
        if self.game_over:
            return

        # 保存当前状态
        original_shape = self.current_shape

        # 旋转
        rotated = list(zip(*self.current_shape[::-1]))
        self.current_shape = [list(row) for row in rotated]

        # 检查碰撞
        if self.check_collision():
            self.current_shape = original_shape

    def lock_piece(self):
        """锁定方块到网格"""
        for y, row in enumerate(self.current_shape):
            for x, cell in enumerate(row):
                if cell:
                    grid_y = self.current_y + y
                    grid_x = self.current_x + x
                    if grid_y >= 0:
                        self.grid[grid_y][grid_x] = self.current_color

    def clear_lines(self):
        """消除满行"""
        lines_cleared = 0

        # 从下往上检查每一行
        for y in range(GRID_HEIGHT-1, -1, -1):
            if all(cell != BLACK for cell in self.grid[y]):
                # 移除满行
                del self.grid[y]
                # 在顶部添加新行
                self.grid.insert(0, [BLACK for _ in range(GRID_WIDTH)])
                lines_cleared += 1
                # 重新检查当前行（因为上方行下移了）
                y += 1

        # 更新分数
        if lines_cleared > 0:
            self.score += lines_cleared * 100

    def hard_drop(self):
        """硬降"""
        if self.game_over:
            return

        # 找到最大下落距离
        dy = 0
        while True:
            self.current_y += 1
            if self.check_collision():
                self.current_y -= 1
                break
            dy += 1

        if dy > 0:
            self.score += dy

    def reset(self):
        """重置游戏"""
        self.grid = [[BLACK for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.score = 0
        self.game_over = False
        self.spawn_piece()

    def draw(self):
        """绘制游戏"""
        # 清屏
        self.screen.fill(BLACK)

        # 绘制网格
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x] != BLACK:
                    pygame.draw.rect(self.screen, self.grid[y][x],
                                     (x*BLOCK_SIZE, y*BLOCK_SIZE, BLOCK_SIZE-1, BLOCK_SIZE-1))

        # 绘制当前方块
        if not self.game_over:
            for y, row in enumerate(self.current_shape):
                for x, cell in enumerate(row):
                    if cell:
                        draw_x = (self.current_x + x) * BLOCK_SIZE
                        draw_y = (self.current_y + y) * BLOCK_SIZE
                        pygame.draw.rect(self.screen, self.current_color,
                                         (draw_x, draw_y, BLOCK_SIZE-1, BLOCK_SIZE-1))

        # 绘制网格线
        for x in range(GRID_WIDTH+1):
            pygame.draw.line(self.screen, GRAY,
                             (x*BLOCK_SIZE, 0), (x*BLOCK_SIZE, SCREEN_HEIGHT))
        for y in range(GRID_HEIGHT+1):
            pygame.draw.line(self.screen, GRAY,
                             (0, y*BLOCK_SIZE), (SCREEN_WIDTH, y*BLOCK_SIZE))

        # 显示分数
        font = pygame.font.Font(None, 36)
        score_text = font.render(f'Score: {self.score}', True, WHITE)
        self.screen.blit(score_text, (10, 10))

        # 显示游戏结束
        if self.game_over:
            font_large = pygame.font.Font(None, 72)
            game_over_text = font_large.render('GAME OVER', True, (255, 0, 0))
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
            self.screen.blit(game_over_text, text_rect)

            restart_text = font.render('Press R to restart', True, WHITE)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 50))
            self.screen.blit(restart_text, restart_rect)

        pygame.display.flip()

    def run(self):
        """游戏主循环"""
        while True:
            current_time = pygame.time.get_ticks()

            # 事件处理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()

                    if self.game_over:
                        if event.key == pygame.K_r:
                            self.reset()
                    else:
                        if event.key == pygame.K_LEFT:
                            self.move(-1, 0)
                        elif event.key == pygame.K_RIGHT:
                            self.move(1, 0)
                        elif event.key == pygame.K_DOWN:
                            self.move(0, 1)
                            self.score += 1
                        elif event.key == pygame.K_z:
                            self.rotate()
                        elif event.key == pygame.K_SPACE:
                            self.hard_drop()

            # 自动下落
            if not self.game_over:
                if current_time - self.drop_time > self.drop_speed:
                    if not self.move(0, 1):
                        self.lock_piece()
                        self.clear_lines()
                        self.spawn_piece()
                    self.drop_time = current_time

            self.draw()
            self.clock.tick(60)

if __name__ == '__main__':
    game = Tetris()
    game.run()
