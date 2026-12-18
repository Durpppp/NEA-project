#git add .
#git commit -m "Describe your changes"
#git push origin main

import pygame
from sys import exit
import math
from random import randint, shuffle
import json

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.original_image = pygame.image.load('graphics/player/player_2.png').convert_alpha()
        self.image = self.original_image
        self.pos = pygame.math.Vector2(width // 4,height // 2)
        self.body_anchor = pygame.math.Vector2(25,28)
        self.angle = 0

        self.rect = self.original_image.get_rect(center=self.pos)
        self.collision_rect = pygame.Rect(0, 0, 60, 60)
        self.collision_rect.center = self.pos
        
        self.mask =  pygame.mask.Mask((60, 60), fill=True)
        #self.mask_img = self.mask.to_surface(setcolor=(255, 0, 0, 255), unsetcolor=(0, 0, 0, 0))

        self.movement_speed = 3
        self.time = 0
        self.dash_dist = 50
        self.dashing = False
        self.mid_dash = self.dash_dist
        self.dash_cooldown = 0



        self.start_gold = 100
        self.gold = self.start_gold

        self.health_total = 100
        self.health = self.health_total
        self.attack_damage = 100
        self.damage_reduction = 0
        self.weapon_level = 0
        self.armor_level = 0

        original_player_attack_1 = pygame.image.load('graphics/player/attack/attack_1.png').convert_alpha()
        player_attack_1 = pygame.transform.scale(original_player_attack_1, (100,100))
        self.attack_index = 0
        self.player_attack = [player_attack_1]
        
        self.original_attack_img = self.player_attack [self.attack_index]
        self.attack_img = self.original_attack_img
        self.player_attack_rect = self.original_attack_img.get_rect (midleft = self.rect.midright)
        self.attack = False
        self.attack_cooldown = 0
        self.attack_speed = 0
        self.mid_attack = False
        self.original_attack_range = pygame.Vector2(self.rect.midright) - pygame.Vector2(self.rect.center)
        self.attack_x = 0 
        self.attack_y = 0
        self.attack_dist = 0 

        self.original_player_combat_surf = pygame.image.load('graphics/player/player_2.png').convert_alpha()
        self.player_combat_surf = pygame.transform.rotozoom(self.original_player_combat_surf, 0, 3)
        self.player_combat_rect = self.player_combat_surf.get_rect(center = (360,360))


    def player_rotation(self): 
        self.mouse_coords = pygame.mouse.get_pos()

        self.x_change_mouse_player = self.mouse_coords[0] - self.pos.x
        self.y_change_mouse_player = self.mouse_coords[1] - self.pos.y

        self.angle = math.degrees(math.atan2(self.y_change_mouse_player, self.x_change_mouse_player))
        rotation_angle = - self.angle

        self.image = pygame.transform.rotate(self.original_image, rotation_angle)
        
        original_offset = (self.body_anchor - pygame.math.Vector2(self.original_image.get_size()) / 2)
        rotated_offset = original_offset.rotate( -rotation_angle)
        image_center = self.pos - rotated_offset
        self.rect = self.image.get_rect(center=image_center)
        self.update_visual_position()

    def user_input (self):

        self.velocity_x = 0
        self.velocity_y = 0

        keys = pygame.key.get_pressed()
        if keys[pygame.K_q]:
            if self.dash_cooldown <= 0 :
                self.dashing = True
        
        if keys[pygame.K_w]:
            self.velocity_y -= self.movement_speed
        if keys[pygame.K_s]:
            self.velocity_y += self.movement_speed
        if keys[pygame.K_a]:
            self.velocity_x -= self.movement_speed
        if keys[pygame.K_d]:
            self.velocity_x += self.movement_speed
        if pygame.mouse.get_pressed() == (1, 0, 0) or keys[pygame.K_SPACE]:
            self.attack = True
            self.is_attacking()
        else:
            self.attack = False
        
        if self.velocity_x != 0 and self.velocity_y != 0:
            self.velocity_x /= math.sqrt(2)
            self.velocity_y /= math.sqrt(2)

    def move(self):
        steps_x = max(1, math.ceil(abs(self.velocity_x)))
        step_x = self.velocity_x / steps_x

        for i in range(steps_x):
            old_x = self.pos.x
            self.pos.x += step_x
            self.collision_rect.centerx = round(self.pos.x)

            for i in map_group:
                offset = (i.rect.x - self.collision_rect.x, i.rect.y - self.collision_rect.y)

                if self.mask.overlap(i.mask, offset) or self.pos.x < 0 or self.pos.x > width:
                    self.pos.x = old_x
                    self.collision_rect.centerx = round(old_x)
                    
        steps_y = max(1, math.ceil(abs(self.velocity_y)))
        step_y = self.velocity_y / steps_y

        for i in range(steps_y):
            old_y = self.pos.y
            self.pos.y += step_y
            self.collision_rect.centery = round(self.pos.y)

            for i in map_group:
                offset = (i.rect.x - self.collision_rect.x, i.rect.y - self.collision_rect.y)

                if self.mask.overlap(i.mask, offset) or self.pos.y < 0 or self.pos.y > height:
                    self.pos.y = old_y
                    self.collision_rect.centery = round(old_y)
        self.update_visual_position()

    def update_visual_position(self):
        rotation_angle = - self.angle

        original_offset = (self.body_anchor - pygame.Vector2(self.original_image.get_size()) / 2)
        rotated_offset = original_offset.rotate(-rotation_angle)
        
        image_center = self.pos - rotated_offset
        self.rect = self.image.get_rect(center=(round(image_center.x), round(image_center.y)))

    def dash(self):
        if self.dashing == True:
            if self.mid_dash >=0:
                self.velocity_x = self.mid_dash * math.cos( math.radians( self.angle))
                self.velocity_y = self.mid_dash * math.sin( math.radians( self.angle))
                self.mid_dash -= 5

                #if self.velocity_x != 0 and self.velocity_y != 0:
                 #   self.velocity_x /= math.sqrt(2)
                  #  self.velocity_y /= math.sqrt(2)
            else:
                self.dashing = False
                self.dash_cooldown = 30
                self.mid_dash = self.dash_dist

    def is_attacking(self):
        if self.attack_cooldown == 0:
            self.attack_cooldown = 60
            self.attack_x = (math.cos(math.radians(self.angle))) * self.original_attack_range.x
            self.attack_y = (math.sin(math.radians(-self.angle))) * self.original_attack_range.x
            self.attack_img = pygame.transform.rotate(self.original_attack_img, - self.angle)
            self.player_attack_rect = self.attack_img.get_rect (center = (self.rect.centerx + self.attack_x, self.rect.centery - self.attack_y))
            self.attack_speed = 5
            self.mid_attack = True

    def player_death(self):
        global game_state
        if self.health <= 0 :
            game_state = 'death_screen'    
        
    def update(self):
        if self.dashing == False:
            self.player_rotation()
            self.user_input()
        self.move()
        self.player_death()
        self.dash()
        self.dash_cooldown -= 1

        if self.attack_speed > 0 :
            screen.blit(self.attack_img, self.player_attack_rect)
            self.attack_speed -= 1
            self.mid_attack = True
        else:
            self.mid_attack = False
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1

class Enemy(pygame.sprite.Sprite):
    def __init__(self,position,enemy_type):
        super().__init__(enemy_group, all_sprites_group)

        if enemy_type == 'snail':
            snail_1 = pygame.image.load('graphics/enemy/snail/snail1.png').convert_alpha()
            self.frame = [snail_1]

            self.original_snail_combat_surf = pygame.image.load('graphics/enemy/snail/snail1.png').convert_alpha()
            self.combat_surf = pygame.transform.rotozoom(self.original_snail_combat_surf, 0, 2)
            self.combat_rect = self.combat_surf.get_rect(center = (960,260))
            
            self.health = 100
            self.speed = 4

            self.vision_rad = 200
            
            self.damage = 5
            self.attack_time = 90
            
            
            self.gold_drop = 50

        if enemy_type == 'zombie':
            zombie_1 = pygame.image.load('graphics/enemy/zombie/zombie1.png').convert_alpha()
            self.frame = [zombie_1]

            self.original_zombie_combat_surf = pygame.image.load('graphics/enemy/zombie/zombie_combat1.png').convert_alpha()
            self.combat_surf = pygame.transform.rotozoom(self.original_zombie_combat_surf, 0, 2)
            self.combat_rect = self.combat_surf.get_rect(center = (960,260))
            
            self.health = 70
            self.speed = 2

            self.vision_rad = 400
            
            self.damage = 10
            self.attack_time = 50
            
            self.gold_drop = 50

        
        self.attack_now_time = 0    
        self.animation_index = 0
        self.image = self.frame[self.animation_index]
        
        self.rect = self.image.get_rect()
        self.rect.center = position

        self.position = pygame.math.Vector2(position)
        self.direction = pygame.math.Vector2()
        self.velocity = pygame.math.Vector2()
        

    def chase_player(self):
        player_vector = pygame.math.Vector2(player.pos)
        enemy_vector = pygame.math.Vector2(self.rect.center)
        distance = (player_vector - enemy_vector).magnitude()
        if distance <= self.vision_rad:

            if distance > 0 :
                self.direction = (player_vector - enemy_vector).normalize()
            else:
                self.direction = pygame.math.Vector2()

            self.velocity = self.direction * self.speed
            self.position += self.velocity

            self.rect.centerx = self.position.x
            self.rect.centery = self.position.y

    def update(self):
        self.chase_player()

class Map(pygame.sprite.Sprite):
    def __init__(self,):
        super().__init__()
        self.rock_img_orig = pygame.image.load('graphics/background/rock_1.png').convert_alpha()
        self.rock_img = pygame.transform.rotozoom(self.rock_img_orig, 0, 2)
        self.rock_rect = self.rock_img.get_rect()
        self.rock_mask = pygame.mask.from_surface(self.rock_img)

        self.shop_img_orig = pygame.image.load('graphics/background/shop.png').convert_alpha()
        self.shop_img = pygame.transform.rotozoom(self.shop_img_orig, 0, 2)
        self.shop_rect = self.shop_img.get_rect(center = (width //2, height // 2))
        self.shop_mask = pygame.mask.from_surface(self.shop_img)
        

        self.objects = ['rock']
        self.map_id = 0
        self.total_maps = 10

    def get_object(self):
        
        self.object = self.objects[randint(0, len(self.objects) - 1)]
        if self.object == 'rock':
            self.image = self.rock_img
            self.rect = self.rock_rect
            self.mask = self.rock_mask

    def special_map(self):
        self.image = self.shop_img
        self.rect = self.shop_rect
        self.mask = self.shop_mask
        

    def get_map(self):
        if self.map_id == 0:
            self.map_id = randint(1, self.total_maps)

    def load_map(self):
        map_positions = {
            1: (width // 6, height // 3),
            2: (2 * width // 6, height // 3),
            3: (3 * width // 6, height // 3),
            4: (4 * width // 6, height // 3),
            5: (5 * width // 6, height // 3),
            6: (width // 6, 2 * height // 3),
            7: (2 * width // 6, 2 * height // 3),
            8: (3 * width // 6, 2 * height // 3),
            9: (4 * width // 6, 2 * height // 3),
            10: (5 * width // 6, 2 * height // 3)
        }
        if self.map_id not in map_positions:
            raise ValueError(f'Invalid map ID: {self.map_id}')
        self.rect.center = map_positions[self.map_id]

    def update(self):
        if game_level == 0:
            self.special_map()
        else:   
            self.get_map()
            self.get_object()
            self.load_map()
            
class button(pygame.sprite.Sprite):
    def __init__(self, position, text, size=None, normal_color='blue',
                 hover_color='red', text_color='yellow', border_color='yellow'):
        super().__init__()
        self.font = pygame.font.Font('font/Pixeltype.ttf',50)
        self.normal_color = normal_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_color = border_color
        self.size = size
        self.set_text(text)
        self.set_position(position)

    def set_text(self, text):
        self.text_surf = self.font.render(text, False, self.text_color)
        if self.size == None:
            rect_size = (self.text_surf.get_width() + 20,
                         self.text_surf.get_height() + 10)
        else:
            rect_size = self.size

        position = getattr(self, 'rect', None)
        if position == None:
            center = (0,0)
        else:
            center = position.center
        
        self.image = pygame.Surface(rect_size, pygame.SRCALPHA)
        self.rect = self.image.get_rect(center = center)
        self.text_rect = self.text_surf.get_rect(center = self.rect.center)

    def set_normal_color(self, colour):
        self.normal_color = colour

    def set_position(self, position):
        self.rect.center = position
        self.text_rect = self.text_surf.get_rect(center = self.rect.center)

    def draw(self):
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos):
            colour = self.hover_color
        else:
            colour = self.normal_color
        pygame.draw.rect(screen, colour, self.rect)
        pygame.draw.rect(screen, self.border_color, self.rect, 3)
        screen.blit(self.text_surf, self.text_rect)

    def is_clicked(self):
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos) and pygame.mouse.get_pressed()[0]:
            return True
        return False
    
    def hover(self):
        self.draw()

    def update(self):
        self.draw()

def load_shop():
    screen.fill('black')

    shop_surf = main_1_font.render('SHOP', False, 'yellow')
    shop_rect = shop_surf.get_rect(center=(width // 2, 55))
    screen.blit(shop_surf, shop_rect)

    player_gold_surf = main_1_font.render((f'gold: {player.gold}'),False,('yellow'))
    player_gold_rect = player_gold_surf.get_rect(center=(width // 2, 105))
    screen.blit(player_gold_surf, player_gold_rect)

    description_font = pygame.font.Font('font/Pixeltype.ttf', 30)
    health_upgrade_cost = 50
    weapon_upgrade_cost = 100
    armor_upgrade_cost = 75

    upgrades = [
        (
            'Health Upgrade',
            f'+25 maximum health\nCurrent: {player.health_total}\nCost: {health_upgrade_cost} gold',
            health_upgrade_cost,
            'health'
        ),
        (
            'Weapon Upgrade',
            f'+25 attack damage\nCurrent: {player.attack_damage}\nCost: {weapon_upgrade_cost} gold',
            weapon_upgrade_cost,
            'weapon'
        ),
        (
            'Armor Upgrade',
            f'-2 damage taken\nCurrent reduction: {player.damage_reduction}\nCost: {armor_upgrade_cost} gold',
            armor_upgrade_cost,
            'armor'
        )
    ]

    global health_buy_button, weapon_buy_button, armor_buy_button, shop_back_button
    buy_buttons = [health_buy_button, weapon_buy_button, armor_buy_button]

    for index, (title, description, cost, upgrade_name) in enumerate(upgrades):
        card_rect = pygame.Rect(70 + index * 410, 180, 350, 380)
        pygame.draw.rect(screen, 'navy', card_rect)
        pygame.draw.rect(screen, 'yellow', card_rect, 3)

        title_surf = main_1_font.render(title, False, 'yellow')
        title_rect = title_surf.get_rect(center=(card_rect.centerx, card_rect.top + 45))
        screen.blit(title_surf, title_rect)

        description_y = card_rect.top + 105
        for line in description.split('\n'):
            line_surf = description_font.render(line, False, 'white')
            line_rect = line_surf.get_rect(center=(card_rect.centerx, description_y))
            screen.blit(line_surf, line_rect)
            description_y += 38

        buy_position = (card_rect.centerx, card_rect.bottom - 70)
        buy_button = buy_buttons[index]
        buy_button.set_position(buy_position)
        buy_button.set_normal_color('green' if player.gold >= cost else 'grey')
        buy_button.update()

    shop_back_button.set_position((width // 2, 650))
    shop_back_button.update()

def load_level():
    map_group.empty()
    map_group.add(Map())

    enemy_group.empty()
    enemy_spawn = enemy_spawns[randint(0, len(enemy_spawns) - 1)]
    enemy_type = enemy_types[randint(0, len(enemy_types) - 1)]
    enemy_group.add(Enemy(enemy_spawn, enemy_type))

    player.pos = pygame.math.Vector2(width // 4, height // 2)

def get_question(dict):
    global ans_lst, answer, question, answer_id
    answer_id = randint(0,questions_dict_len ) 

    question = questions_dict['questions'][answer_id]['text']
    answer = questions_dict['questions'][answer_id]['answer']
    other_ans_lst = questions_dict['questions'][answer_id]['other_ans']
    shuffle(other_ans_lst)
    while len(other_ans_lst) >= 4:
        other_ans_lst.pop(0)
    
    ans_lst = other_ans_lst[:]
    ans_lst.append(answer)
    shuffle(ans_lst)
    
def setup_combat(x):
    global answer_1_rect, answer_2_rect, answer_3_rect, answer_4_rect
    screen.blit(combat_bachground,(0,0))
    screen.blit(player.player_combat_surf, player.player_combat_rect)
    screen.blit(x.combat_surf, x.combat_rect)

    health_surf = main_1_font.render((f'health: {player.health}'),False,('yellow'))
    screen.blit(health_surf,health_rect)
    enemy_health_surf = main_1_font.render((f'enemy health: {x.health}'),False,('yellow'))
    enemy_health_rect = health_surf.get_rect(center = (1080,100))
    screen.blit(enemy_health_surf,enemy_health_rect)

    
    
    question_surf = main_1_font.render((question),False,('yellow'))
    question_rect = question_surf.get_rect(center = (width // 2, 550))
    screen.blit(question_surf, question_rect)

    answer_1_surf = main_1_font.render((ans_lst[0]),False,('yellow'))
    answer_1_rect = answer_1_surf.get_rect(center = (width // 5, 620))
    pygame.draw.rect(screen,'blue', answer_1_rect, 0)
    screen.blit(answer_1_surf, answer_1_rect)

    answer_2_surf = main_1_font.render((ans_lst[1]),False,('yellow'))
    answer_2_rect = answer_2_surf.get_rect(center = ((2 * width) // 5, 620))
    pygame.draw.rect(screen,'blue', answer_2_rect, 0)
    screen.blit(answer_2_surf, answer_2_rect)

    answer_3_surf = main_1_font.render((ans_lst[2]),False,('yellow'))
    answer_3_rect = answer_3_surf.get_rect(center = ((3 * width) // 5, 620))
    pygame.draw.rect(screen,'blue', answer_3_rect, 0)
    screen.blit(answer_3_surf, answer_3_rect)
    

    answer_4_surf = main_1_font.render((ans_lst[3]) ,False,('yellow'))
    answer_4_rect = answer_4_surf.get_rect(center = ((4 * width) // 5, 620))
    pygame.draw.rect(screen,'blue', answer_4_rect, 0)
    screen.blit(answer_4_surf, answer_4_rect)

def answer_check(ans):
    if answer == ans:
        current_enemy.health -= player.attack_damage
        current_enemy.attack_now_time = 0
        return True
    else:

        return False

def add_accuarcy(correct, dict_1, dict_2):
    for x in dict_2['player_stats']:
        if x['sub_topic'] == dict_1['questions'][answer_id]['sub_topic']:
            x['no_asked'] += 1
            if correct == True:
                x['no_correct'] += 1
            if x['no_correct'] > 0:
                x['accuracy'] = (x['no_correct']) / (x['no_asked'])
    

#json
with open('my_questions.json','r') as f:
    questions_dict = json.loads(f.read())

#json_string = json.dumps(questions_dict, indent=4)
#with open('my_questions.json', 'w') as f:
#    f.write(json_string)

with open('playerID.json','r') as f:
    player_id_dict = json.loads(f.read())

#json_string = json.dumps(player_id_dict, indent=4)
#with open('playerID.json', 'w') as f:
#    f.write(json_string)


#game load
height = 720
width = 1280
pygame.init()
screen = pygame.display.set_mode((width,height))
pygame.display.set_caption('NEA Project')
clock = pygame.time.Clock()

game_state = 'main_menu'
game_level = 0
game_level_time = 0

#map
background = pygame.image.load('graphics/background/background.png').convert_alpha()
original_combat_bachground = pygame.image.load('graphics/background/combat_background.png').convert_alpha()
combat_bachground = pygame.transform.scale(original_combat_bachground,(width, height))

exit_img = pygame.image.load('graphics/background/exit.png').convert_alpha()
exit_img = pygame.transform.scale(exit_img,(300,300))
exit_rect = exit_img.get_rect(center = (width, height / 2))


map_group = pygame.sprite.Group()


#buttons
button_group = pygame.sprite.Group()
main_menu_button = button((width // 2, height // 2), 'press to start')
back_to_menu_button = button((width // 2, height // 2 + 100), 'back to menu')
health_buy_button = button((0, 0), 'BUY 50 GOLD', size=(220, 55), normal_color='green', text_color='white')
weapon_buy_button = button((0, 0), 'BUY 100 GOLD', size=(220, 55), normal_color='green', text_color='white')
armor_buy_button = button((0, 0), 'BUY 75 GOLD', size=(220, 55), normal_color='green', text_color='white')
shop_back_button = button((width // 2, 650), 'RETURN', size=(220, 55), normal_color='blue', text_color='yellow')

#shop
buy_timer = 0
shop_timer = 0


#questions
questions_dict_len = len(questions_dict)
user_ans = 0
ans_correct = False
question_given = False

#player
all_sprites_group = pygame.sprite.Group()


#relationship
enemy_hit_detection = 0
hit_detection = True

#enemy
enemy_spawns = [(400,400),(0,0),(700,400),(400,700),(0,700),(700,0)]
enemy_types = ['snail']
enemy_group = pygame.sprite.Group()
current_enemy = None


#text
main_1_font = pygame.font.Font('font/Pixeltype.ttf',50)




while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()



        if game_state == 'combat':
            if event.type == pygame.MOUSEBUTTONDOWN:
                    if answer_1_rect.collidepoint(event.pos):
                        ans_correct = answer_check(ans_lst[0])
                        add_accuarcy( ans_correct, questions_dict, player_id_dict)
                        question_given = False
                        
                    if answer_2_rect.collidepoint(event.pos):
                        ans_correct = answer_check(ans_lst[1])
                        add_accuarcy(ans_correct, questions_dict, player_id_dict)
                        question_given = False

                    if answer_3_rect.collidepoint(event.pos):
                        ans_correct = answer_check(ans_lst[2])
                        add_accuarcy(ans_correct, questions_dict, player_id_dict)
                        question_given = False

                    if answer_4_rect.collidepoint(event.pos):
                        ans_correct = answer_check(ans_lst[3])
                        add_accuarcy(ans_correct, questions_dict, player_id_dict)
                        question_given = False


    if game_state == 'main_menu':
        screen.blit(background,(-width // 2,- height // 2))
        main_menu_button.update()
        if main_menu_button.is_clicked():

            main_menu_button.kill()
            button_group.empty()
            
            map_group.empty()
            map = Map()
            map_group.add(map)
            game_level = 0

            all_sprites_group.empty()
            player = Player()
            all_sprites_group.add(player)
            health_surf = main_1_font.render((f'health: {player.health}'),False,('yellow'))
            health_rect = health_surf.get_rect(center = (100,100))
            
            enemy_group.empty()

            game_state = 'game'

      
    if game_state == 'game':

        screen.blit(background,(-width // 2,- height // 2))

        
        if not enemy_group:
            #after completed level
            screen.blit(exit_img,exit_rect)
            if exit_rect.collidepoint(player.pos) and player.pos.x >=1279:
                
                load_level()
                game_level += 1
                game_level_time = 0

        if game_level_time < 60:
            game_level_time += 1
            game_level_surf = main_1_font.render((f'level: {game_level}'),False,('yellow'))
            game_level_rect = game_level_surf.get_rect(center = (width // 2, 100))
            screen.blit(game_level_surf,game_level_rect)



        #sprites
        map_group.update()
        map_group.draw(screen)

        all_sprites_group.update()
        all_sprites_group.draw(screen)


        #ui
        health_surf = main_1_font.render((f'health: {player.health}'),False,('yellow'))
        screen.blit(health_surf,health_rect)

        shop_timer += 1
        for i in map_group:
            if player.collision_rect.colliderect(i.rect) and game_level % 5 == 0:
                    if shop_timer >= 120:
                        game_state = 'shop'

        for e in enemy_group:
            #player attack
            if player.player_attack_rect.colliderect(e.rect) and hit_detection == True and player.mid_attack == True:
                game_state = 'combat'
                hit_detection = False
                current_enemy = e
            
            #enemy attack
            if player.collision_rect.colliderect(e.rect) and int(enemy_hit_detection) >= 1:
                enemy_hit_detection = 0
                player.health -= max(1, e.damage - player.damage_reduction)
        
        if player.attack_cooldown == 0 :
            hit_detection = True

        if player.health <= 0:
            game_state = 'death_screen'
            current_enemy = None
        
        enemy_hit_detection += 0.1
        #screen.blit(player.mask_img, player.collision_rect)
        #pygame.draw.rect(screen, 'yellow', player.rect, 2)
        #pygame.draw.rect(screen, 'green', player.collision_rect, 2)


    if game_state == 'shop':
        load_shop()
        buy_timer += 1
        if buy_timer >= 30:
            if health_buy_button.is_clicked():
                buy_timer = 0
                if player.gold >= 50:
                    player.gold -= 50
                    player.health_total += 25
                    player.health += 25
            elif weapon_buy_button.is_clicked():
                buy_timer = 0
                if player.gold >= 100:
                    player.gold -= 100
                    player.attack_damage += 25
                    player.weapon_level += 1
            elif armor_buy_button.is_clicked():
                buy_timer = 0
                if player.gold >= 75:
                    player.gold -= 75
                    player.damage_reduction += 2
                    player.armor_level += 1
            elif shop_back_button.is_clicked():
                buy_timer = 0
                shop_timer = 0
                game_state = 'game'


    if game_state =='combat':
        #setup
        if question_given == False:
            get_question(questions_dict)
            question_given = True
        setup_combat(current_enemy)

        #player damage
        if current_enemy.health <= 0:
            game_state = 'game'
            current_enemy.kill()
            player.gold += current_enemy.gold_drop
            current_enemy.attack_now_time = 0
            current_enemy = None

        #enemy damage
        else:
            current_enemy.attack_now_time += 1
            if current_enemy.attack_now_time >= current_enemy.attack_time:
                player.health -= max(1, current_enemy.damage - player.damage_reduction)
                current_enemy.attack_now_time = 0
        if player.health <= 0:
            game_state = 'death_screen'
            current_enemy.attack_now_time = 0
            current_enemy = None

        
    if game_state == 'death_screen':
        screen.fill('black')

        death_surf = main_1_font.render((f'you died'),False,('yellow'))
        death_rect = death_surf.get_rect(center = (width // 2, height // 2))
        screen.blit(death_surf,death_rect)

        back_to_menu_button.update()
        if back_to_menu_button.is_clicked():
            back_to_menu_button.kill()
            button_group.empty()
            game_state = 'main_menu'
            player.health = player.health_total
            player.gold = player.start_gold
            all_sprites_group.empty()
            enemy_group.empty()
            map_group.empty()


        
        


    pygame.display.update()
    clock.tick(60)