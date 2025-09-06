import pygame
import random
from os import path
from constantes import *

# # Estabelece a pasta que contem as figuras e sons.
img_dir = path.join(path.dirname(__file__), 'assets/img')

# Class que representa os blocos do cenário
class Tile(pygame.sprite.Sprite):

    # Construtor da classe.
    def __init__(self, tile_img, row, column):
        # Construtor da classe pai (Sprite).
        pygame.sprite.Sprite.__init__(self)

        # Aumenta o tamanho do tile.
        tile_img = pygame.transform.scale(tile_img, (TILE_SIZE, TILE_SIZE))

        # Define a imagem do tile.
        self.image = tile_img
        # Detalhes sobre o posicionamento.
        self.rect = self.image.get_rect()

        # Posiciona o tile
        self.rect.x = TILE_SIZE * column
        self.rect.y = TILE_SIZE * row


# NOVA CLASSE-BASE ---- refatoração APS4: unificado em self.score ----
class BasePlayer(pygame.sprite.Sprite):
    def __init__(self, img_idle, img_run_dir, img_run_esq,
                 blocks, hazards, door_group, diamonds,
                 start_fase, start_score):
        super().__init__()
        # imagens
        self.img_idle = pygame.transform.scale(img_idle, (PLAYER_WIDTH, PLAYER_HEIGHT))
        self.img_run_dir = pygame.transform.scale(img_run_dir, (PLAYER_WIDTH, PLAYER_HEIGHT))
        self.img_run_esq = pygame.transform.scale(img_run_esq, (PLAYER_WIDTH, PLAYER_HEIGHT))
        self.image = self.img_idle

        # colisão/ambiente
        self.blocks = blocks
        self.hazards = hazards           # lista/tupla de grupos perigosos (para manter a ideia da refatoração APAS4)
        self.door_group = door_group
        self.diamonds = diamonds

        # estado
        self.rect = self.image.get_rect()
        self.rect.x = TILE_SIZE
        self.rect.bottom = HEIGHT - TILE_SIZE
        self.speedx = 0
        self.speedy = 0
        self.state = STILL
        self.alive = 'alive'
        self.fase_atual = start_fase
        self.fase = start_fase
        self.score = start_score  # score do próprio player

    def jump(self):
        if self.state == STILL:
            self.speedy -= JUMP_SIZE
            self.state = JUMPING

    def _apply_gravity_and_vertical_move(self):
        self.speedy += GRAVITY
        if self.speedy > 0:
            self.state = FALLING
        self.rect.y += self.speedy

    def _handle_vertical_collisions(self):
        for collision in pygame.sprite.spritecollide(self, self.blocks, False):
            if self.speedy > 0:
                self.rect.bottom = collision.rect.top
                self.speedy = 0
                self.state = STILL
            elif self.speedy < 0:
                self.rect.top = collision.rect.bottom
                self.speedy = 0
                self.state = STILL

    def _collect_diamonds(self):
        if pygame.sprite.spritecollide(self, self.diamonds, True):
            self.score += 100

    def _check_hazards(self):
        # morre se tocar o topo do bloco perigoso enquanto cai/encosta por cima
        for group in self.hazards:
            for collision in pygame.sprite.spritecollide(self, group, False):
                if self.rect.bottom < collision.rect.top + TILE_SIZE/2:
                    self.alive = 'dead'
                    return

    def _move_horizontal_and_animate(self):
        self.rect.x += self.speedx
        if self.speedx > 0:
            self.image = self.img_run_dir
        elif self.speedx < 0:
            self.image = self.img_run_esq
        else:
            self.image = self.img_idle

        if self.rect.left < 0:
            self.rect.left = 0
        elif self.rect.right >= WIDTH:
            self.rect.right = WIDTH - 1

        for collision in pygame.sprite.spritecollide(self, self.blocks, False):
            if self.speedx > 0:
                self.rect.right = collision.rect.left
            elif self.speedx < 0:
                self.rect.left = collision.rect.right

    def _check_door_and_advance(self):
        for door in pygame.sprite.spritecollide(self, self.door_group, False):
            if self.rect.right < door.rect.right + 5 and self.rect.left > door.rect.left - 5:
                self.rect.center = door.rect.center
                self.fase = str(int(self.fase_atual) + 1)

    def update(self):
        self._apply_gravity_and_vertical_move()
        self._collect_diamonds()
        self._check_hazards()
        self._handle_vertical_collisions()
        self._move_horizontal_and_animate()
        self._check_door_and_advance()


# SUBCLASSES ENXUTAS ---- refatoração APS4: unificado em self.score ----
class Player_Fogo(BasePlayer):
    def __init__(self, img_idle, img_run_dir, img_run_esq,
                 blocks, agua, veneno, porta_fogo,
                 blocos_inimigo_verde, diamantes_fogo, score_fogo, fase):
        hazards = (agua, veneno, blocos_inimigo_verde)
        super().__init__(img_idle, img_run_dir, img_run_esq,
                         blocks, hazards, porta_fogo, diamantes_fogo,
                         fase, score_fogo)

class Player_Agua(BasePlayer):
    def __init__(self, img_idle, img_run_dir, img_run_esq,
                 blocks, fogo, veneno, porta_agua,
                 blocos_inimigo_verde, diamantes_agua, score_agua, fase):
        hazards = (fogo, veneno, blocos_inimigo_verde)
        super().__init__(img_idle, img_run_dir, img_run_esq,
                         blocks, hazards, porta_agua, diamantes_agua,
                         fase, score_agua)



#Classe inimigo, movimento aleatório:
class Inimigo_Agua(pygame.sprite.Sprite):
    def __init__(self, pos_x, pos_y, largura, altura, velocidade):
        super().__init__()
        self.image = pygame.Surface((largura, altura))
        self.image.fill((0, 135, 0))  # Define a cor do inimigo (vermelho)
        self.rect = self.image.get_rect(topleft=(pos_x, pos_y))
        self.velocidade = velocidade
        self.direcao = random.choice([-1, 1])  # Define a direção inicial (esquerda ou direita)
        self.limite_esquerdo = pos_x - 2*largura
        self.limite_direito = pos_x + 2*largura

    def update(self):
        self.rect.x += self.velocidade * self.direcao
        if self.rect.left <= self.limite_esquerdo or self.rect.right >= self.limite_direito:
            self.direcao *= -1

#Classe diamante_agua:
class Diamante_Agua(pygame.sprite.Sprite):
    def __init__(self, pos_x, pos_y, imagem):
        super().__init__()
        self.image = pygame.transform.scale(pygame.image.load(imagem),(20,20)).convert_alpha()
        self.rect = self.image.get_rect(topleft=(pos_x, pos_y))

#Classe diamante_fogo:
class Diamante_Fogo(pygame.sprite.Sprite):
    def __init__(self, pos_x, pos_y, imagem):
        super().__init__()
        self.image = pygame.transform.scale(pygame.image.load(imagem),(20,20)).convert_alpha()
        self.rect = self.image.get_rect(topleft=(pos_x, pos_y))
    

class Scoreboard:
    def __init__(self, x, y, font_size=30, imagem_path="estrela_score.png"):
        self.score = 0  # Inicializa o score com 0
        self.font = pygame.font.Font(None, font_size)
        self.position = (x, y)
        
        # Carrega a imagem do diamante
        self.imagem_diamante = pygame.image.load(imagem_path)
        
        # Redimensiona a imagem do diamante para as dimensões desejadas
        TILE_SIZE = 30  # Ajuste o valor conforme necessário
        self.imagem_diamante = pygame.transform.scale(self.imagem_diamante, (TILE_SIZE, TILE_SIZE))
        
        # Obtém o retângulo da imagem do diamante e define sua posição inicial
        self.retangulo_diamante = self.imagem_diamante.get_rect()
        self.retangulo_diamante.center = self.position

    def set_score(self, score_agua, score_fogo):
        self.score = score_agua + score_fogo         #Define o score como a soma de dois valores

    def update_score(self, score_agua, score_fogo):
        self.score += score_agua + score_fogo         #Atualiza o score somando os valores fornecidos

    def draw(self, surface):
        # Desenha a imagem do diamante
        surface.blit(self.imagem_diamante, self.retangulo_diamante)

        # Renderiza o score como texto
        score_surface = self.font.render(f'{self.score}', True, (255, 255, 255))
        score_rect = score_surface.get_rect()

        # Ajusta a posição do texto para centralizar verticalmente em relação à imagem do diamante
        texto_position = (
            self.position[0] + self.retangulo_diamante.width  ,  # Espaçamento horizontal
            self.position[1] - (score_rect.height // 3) + (self.retangulo_diamante.height // 100)  # Centralização vertical
        )
        
        # Desenha o texto na posição calculada
        surface.blit(score_surface, texto_position)