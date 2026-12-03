import os
import pygame
from src.core.settings import WIDTH, HEIGHT


ITEM_DEFINITIONS = {
    "apple": {
        "name": "Táo hồi phục", "description": "Hồi 30 HP.", "usable": True,
        "effect": "heal", "value": 30, "stackable": True, "max_stack": 512,
        "icon": "assets/icon/food/Apple.png",
    },
    "monster_gel": {
        "name": "Gel quái vật", "description": "Nguyên liệu dùng để chế tạo.",
        "usable": False, "stackable": True, "max_stack": 512,
    },
}


class Inventory:
    TABS = ("Hành trang", "Kĩ năng", "Tiềm năng", "Thông tin", "Trang bị", "Thoát")
    SKILLS = (
        {"name": "Slash", "cost": 10, "multiplier": 1.5, "cooldown": 3, "icon": "assets/skills/warrior/Slash.png", "description": "Chém một mục tiêu ở gần."},
        {"name": "Double Slash", "cost": 20, "multiplier": 2, "cooldown": 6, "icon": "assets/skills/warrior/Double_Slash.png", "description": "Gây sát thương lớn lên một mục tiêu."},
        {"name": "Break Shield", "cost": 15, "multiplier": 1, "cooldown": 8, "icon": "assets/skills/warrior/Break_Shield.png", "description": "Gây sát thương và giảm phòng thủ mục tiêu."},
    )
    GEAR = (
        {"name": "Kiếm tập sự", "slot": "weapon", "attack": 3, "icon": "assets/equipments/Weapon/Sword_Level1.png"},
        {"name": "Mũ vải", "slot": "hat", "defense": 2, "icon": "assets/equipments/Hat/Hat_Level5.png"},
        {"name": "Nhẫn đồng", "slot": "ring", "critical_rate": 0.05, "icon": "assets/equipments/Ring/Ring_Level4.png"},
    )
    POTENTIALS = (("attack", "Tấn công"), ("defense", "Phòng thủ"),
                  ("hp", "HP tối đa"), ("speed", "Tốc độ"))
    COLUMNS = 5
    ROWS = 6

    def __init__(self, saved=None):
        self.open = False
        self.tab = 0
        self.selected = 0
        self.icon_cache = {}
        self.notification = ""
        self.notification_until = 0
        self.item_detail = None
        self.item_action = 0
        self.quantity_mode = False
        self.quantity_text = ""
        self.items = [{"id": "apple", "quantity": 3}]
        self.potential_points = 3
        self.equipped = {"weapon": None, "hat": None, "ring": None}
        self.learned_skills = [skill["name"] for skill in self.SKILLS]
        self.known_level = 1
        self.skill_levels = {skill["name"]: 1 for skill in self.SKILLS}
        self.skill_points = 3
        self.hotbar = [None] * 5
        self.selected_skill = 0
        self.skill_detail_open = False
        self.skill_actions_open = False
        self.skill_action = 0
        self.assigning_skill = None
        self.skill_row_rects = []
        self.skill_action_rects = []
        slot_size, gap = 54, 8
        start_x = (WIDTH - (5 * slot_size + 4 * gap)) // 2
        self.hotbar_rects = [pygame.Rect(start_x + i * (slot_size + gap), HEIGHT - slot_size - 8, slot_size, slot_size) for i in range(5)]
        if saved:
            self.items = self._load_items(saved.get("items", self.items))
            self.potential_points = saved.get("potential_points", self.potential_points)
            self.equipped.update(saved.get("equipped", {}))
            self.learned_skills = saved.get("learned_skills", self.learned_skills)
            self.known_level = saved.get("known_level", 1)
            self.skill_levels.update(saved.get("skill_levels", {}))
            self.skill_points = saved.get("skill_points", self.skill_points)
            self.hotbar = (saved.get("hotbar", self.hotbar) + [None] * 5)[:5]

    def _load_items(self, saved_items):
        slots = []
        if isinstance(saved_items, dict):
            entries = []
            for name, count in saved_items.items():
                item_id = "apple" if name == "Táo hồi phục" else name
                entries.append({"id": item_id, "quantity": count})
        else:
            entries = saved_items
        for entry in entries:
            if isinstance(entry, dict):
                self.add_item(entry.get("id"), entry.get("quantity", 0), slots)
        return slots

    def add_item(self, item_id, quantity=1, slots=None):
        slots = self.items if slots is None else slots
        definition = ITEM_DEFINITIONS.get(item_id)
        if not definition or quantity <= 0:
            return quantity
        limit = definition.get("max_stack", 1) if definition.get("stackable", False) else 1
        for stack in slots:
            if stack["id"] == item_id and stack["quantity"] < limit:
                added = min(quantity, limit - stack["quantity"])
                stack["quantity"] += added
                quantity -= added
                if quantity == 0:
                    return 0
        while quantity > 0 and len(slots) < self.COLUMNS * self.ROWS:
            added = min(quantity, limit)
            slots.append({"id": item_id, "quantity": added})
            quantity -= added
        return quantity

    def to_dict(self):
        return {"inventory": {"items": [stack.copy() for stack in self.items],
                              "potential_points": self.potential_points,
                              "equipped": self.equipped, "learned_skills": self.learned_skills,
                              "known_level": self.known_level, "skill_levels": self.skill_levels,
                              "skill_points": self.skill_points, "hotbar": self.hotbar}}

    def sync_level(self, player):
        if player.level > self.known_level:
            gained = player.level - self.known_level
            self.potential_points += gained
            self.skill_points += gained
            self.known_level = player.level

    def apply_equipment(self, player):
        bonuses = {"attack": 0, "defense": 0, "critical_rate": 0}
        for gear in self.GEAR:
            if self.equipped.get(gear["slot"]) == gear["name"]:
                for stat in bonuses:
                    bonuses[stat] += gear.get(stat, 0)
        player.equipment_bonus = bonuses

    def _notify(self, message):
        self.notification = message
        self.notification_until = pygame.time.get_ticks() + 2400

    def _close_dialog(self):
        self.item_detail = None
        self.quantity_mode = False
        self.quantity_text = ""

    def handle_event(self, event, player, monsters):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
            self.open = not self.open
            if not self.open:
                self._close_dialog()
                self.skill_detail_open = False
                self.skill_actions_open = False
                self.assigning_skill = None
            return True
        if not self.open:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.tab == 1 and self.assigning_skill:
                for index, rect in enumerate(self.hotbar_rects):
                    if rect.collidepoint(event.pos):
                        self.hotbar[index] = self.assigning_skill
                        self.assigning_skill = None
                        self.skill_actions_open = False
                        self._notify(f"Đã gán kỹ năng vào ô {index + 1}.")
                        return True
            if self.tab == 1:
                for index, rect in enumerate(self.skill_action_rects):
                    if self.skill_actions_open and rect.collidepoint(event.pos):
                        self._activate_skill_action(index)
                        return True
                for index, rect in enumerate(self.skill_row_rects):
                    if rect.collidepoint(event.pos):
                        self.selected_skill = index
                        self.skill_detail_open = True
                        self.skill_actions_open = True
                        self.skill_action = 0
                        return True
            if self.tab == 0 and self.quantity_mode:
                if self.quantity_ok_rect.collidepoint(event.pos):
                    self._use_quantity(player)
                elif self.quantity_cancel_rect.collidepoint(event.pos):
                    self.quantity_mode = False
                    self.quantity_text = ""
                return True
            if self.tab == 0 and self.item_detail is not None:
                if self.use_rect.collidepoint(event.pos):
                    self._choose_use(player)
                elif self.drop_rect.collidepoint(event.pos):
                    self._drop_item()
                elif self.cancel_rect.collidepoint(event.pos):
                    self._close_dialog()
                return True
            for index, rect in enumerate(self.tab_rects):
                if rect.collidepoint(event.pos):
                    if index == 5:
                        self.open = False
                        self._close_dialog()
                        self.skill_detail_open = False
                        self.skill_actions_open = False
                        self.assigning_skill = None
                        return True
                    self.tab, self.selected = index, 0
                    self._close_dialog()
                    if index != 1:
                        self.skill_detail_open = False
                        self.skill_actions_open = False
                        self.assigning_skill = None
                    return True
            if self.tab == 0:
                for index, rect in enumerate(self.slot_rects):
                    if rect.collidepoint(event.pos):
                        self.selected = index
                        self.item_detail = index if index < len(self.items) else None
                        self.item_action = 0
                        return True
            return True

        if event.type != pygame.KEYDOWN:
            return True
        if event.key == pygame.K_ESCAPE:
            if self.assigning_skill:
                self.assigning_skill = None
            elif self.quantity_mode:
                self.quantity_mode = False
                self.quantity_text = ""
            elif self.item_detail is not None:
                self._close_dialog()
            else:
                self.open = False
        elif event.key == pygame.K_TAB:
            direction = -1 if event.mod & pygame.KMOD_SHIFT else 1
            self.tab = (self.tab + direction) % len(self.TABS)
            self.selected = 0
            self.skill_detail_open = False
            self.skill_actions_open = False
            self._close_dialog()
        elif self.tab == 1 and self.assigning_skill:
            if pygame.K_1 <= event.key <= pygame.K_5:
                slot = event.key - pygame.K_1
                self.hotbar[slot] = self.assigning_skill
                self.assigning_skill = None
                self.skill_actions_open = False
                self._notify(f"Đã gán kỹ năng vào ô {slot + 1}.")
        elif self.tab == 0 and self.quantity_mode:
            if event.key == pygame.K_BACKSPACE:
                self.quantity_text = self.quantity_text[:-1]
            elif event.key == pygame.K_RETURN:
                self._use_quantity(player)
            elif event.unicode.isdigit() and len(self.quantity_text) < 4:
                self.quantity_text += event.unicode
        elif self.tab == 0 and self.item_detail is not None:
            if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                self.item_action = (self.item_action + (1 if event.key == pygame.K_RIGHT else -1)) % 3
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if self.item_action == 0:
                    self._choose_use(player)
                elif self.item_action == 1:
                    self._drop_item()
                else:
                    self._close_dialog()
        elif self.tab == 1 and event.key in (pygame.K_UP, pygame.K_DOWN):
            self.selected_skill = (self.selected_skill + (1 if event.key == pygame.K_DOWN else -1)) % len(self.SKILLS)
            self.skill_detail_open = True
            self.skill_actions_open = True
        elif self.tab == 1 and self.skill_actions_open and event.key in (pygame.K_LEFT, pygame.K_RIGHT):
            self.skill_action = (self.skill_action + (1 if event.key == pygame.K_RIGHT else -1)) % 3
        elif event.key in (pygame.K_LEFT, pygame.K_RIGHT) and self.tab != 0:
            self.tab = (self.tab + (1 if event.key == pygame.K_RIGHT else -1)) % len(self.TABS)
            self.selected = 0
        elif self.tab == 0 and event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
            col, row = self.selected % self.COLUMNS, self.selected // self.COLUMNS
            col = max(0, min(self.COLUMNS - 1, col + (event.key == pygame.K_RIGHT) - (event.key == pygame.K_LEFT)))
            row = max(0, min(self.ROWS - 1, row + (event.key == pygame.K_DOWN) - (event.key == pygame.K_UP)))
            self.selected = row * self.COLUMNS + col
        elif event.key in (pygame.K_UP, pygame.K_DOWN):
            self.selected = (self.selected + (1 if event.key == pygame.K_DOWN else -1)) % max(1, self._row_count())
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.tab == 1:
                if self.skill_actions_open:
                    self._activate_skill_action(self.skill_action)
                else:
                    self.skill_detail_open = True
                    self.skill_actions_open = True
            else:
                self._activate(player, monsters)
        return True

    def _row_count(self):
        return (len(self.SKILLS) if self.tab == 1 else len(self.POTENTIALS) if self.tab == 2
                else len(self.GEAR) if self.tab == 4 else 1)

    def _choose_use(self, player):
        item = self._selected_item()
        if not item:
            return
        definition = ITEM_DEFINITIONS[item["id"]]
        if not definition.get("usable", False):
            self._notify("Vật phẩm này không thể sử dụng.")
        elif definition.get("stackable", False):
            self.quantity_mode = True
            self.quantity_text = ""
        else:
            self._use_quantity(player, 1)

    def _selected_item(self):
        if self.item_detail is None or self.item_detail >= len(self.items):
            return None
        return self.items[self.item_detail]

    def _use_quantity(self, player, quantity=None):
        item = self._selected_item()
        if not item:
            self._close_dialog()
            return
        if quantity is None:
            try:
                quantity = int(self.quantity_text)
            except ValueError:
                self._notify("Nhập số lượng hợp lệ.")
                return
        if quantity <= 0:
            self._notify("Số lượng phải lớn hơn 0.")
            return
        if quantity > item["quantity"]:
            self._notify("Không đủ số lượng. Hãy chọn lại vật phẩm.")
            self._close_dialog()
            return
        definition = ITEM_DEFINITIONS[item["id"]]
        if not definition.get("usable", False):
            self._notify("Vật phẩm này không thể sử dụng.")
            self.quantity_mode = False
            return
        if definition.get("effect") == "heal":
            if player.hp >= player.max_hp:
                self._notify("HP đã đầy, không thể dùng vật phẩm.")
                self.quantity_mode = False
                return
            player.hp = min(player.max_hp, player.hp + definition.get("value", 0) * quantity)
        elif definition.get("effect") == "restore_mp":
            if player.mp >= player.max_mp:
                self._notify("MP đã đầy, không thể dùng vật phẩm.")
                self.quantity_mode = False
                return
            player.mp = min(player.max_mp, player.mp + definition.get("value", 0) * quantity)
        else:
            self._notify("Vật phẩm chưa có cách sử dụng.")
            self.quantity_mode = False
            return
        item["quantity"] -= quantity
        if item["quantity"] == 0:
            self.items.pop(self.item_detail)
        self._close_dialog()

    def _drop_item(self):
        if self._selected_item():
            self.items.pop(self.item_detail)
            self._notify("Đã vứt bỏ vật phẩm trong ô này.")
        self._close_dialog()

    def _activate_skill_action(self, action):
        skill = self.SKILLS[self.selected_skill]
        name = skill["name"]
        if action == 0:
            level = self.skill_levels[name]
            if level >= 10:
                self._notify("Kỹ năng đã đạt cấp tối đa.")
            elif self.skill_points <= 0:
                self._notify("Không đủ điểm kỹ năng.")
            else:
                self.skill_levels[name] += 1
                self.skill_points -= 1
                self._notify(f"{name} đã tăng lên cấp {self.skill_levels[name]}.")
        elif action == 1:
            self.assigning_skill = name
        else:
            self.skill_detail_open = False
            self.skill_actions_open = False
            self.assigning_skill = None

    def draw_hotbar(self, screen, cooldowns=None):
        small = pygame.font.SysFont("segoeui", 14)
        for index, rect in enumerate(self.hotbar_rects):
            pygame.draw.rect(screen, (35, 42, 54), rect, border_radius=5)
            pygame.draw.rect(screen, (235, 194, 120), rect, 2, border_radius=5)
            pygame.draw.rect(screen, (255, 255, 255), (rect.x + 5, rect.y + 4, 15, 15), border_radius=3)
            screen.blit(small.render(str(index + 1), True, (35, 42, 54)), (rect.x + 9, rect.y + 3))
            skill_name = self.hotbar[index]
            skill = next((entry for entry in self.SKILLS if entry["name"] == skill_name), None)
            if skill:
                self._draw_icon(screen, skill["icon"], (rect.x + 10, rect.y + 17), (34, 34))
                remaining = (cooldowns or {}).get(skill_name, 0)
                if remaining > 0:
                    label = small.render(f"{remaining:.1f}", True, (255, 220, 170))
                    screen.blit(label, (rect.right - label.get_width() - 2, rect.y + 2))
            else:
                screen.blit(small.render("+", True, (160, 170, 185)), (rect.centerx - 4, rect.centery - 7))
        if self.notification and pygame.time.get_ticks() < self.notification_until and not self.open:
            label = small.render(self.notification, True, (255, 235, 170))
            screen.blit(label, (WIDTH // 2 - label.get_width() // 2, HEIGHT - 82))

    def _activate(self, player, monsters):
        if self.tab == 0:
            self.item_detail = self.selected if self.selected < len(self.items) else None
            self.item_action = 0
        elif self.tab == 1:
            skill = self.SKILLS[self.selected]
            if skill["name"] not in self.learned_skills or player.mp < skill["cost"]:
                return
            targets = [m for m in monsters if m.hp > 0]
            target = min(targets, key=lambda m: pygame.Vector2(m.rect.center).distance_to(player.rect.center), default=None)
            if target and pygame.Vector2(target.rect.center).distance_to(player.rect.center) <= 180:
                player.mp -= skill["cost"]
                player.deal_damage(target, skill["multiplier"])
                if target.hp == 0:
                    player.receive_rewards(target.exp_reward, target.currency_reward)
                if skill["name"] == "Break Shield":
                    target.stats["defense"] = max(0, target.stats["defense"] - 5)
        elif self.tab == 2 and self.potential_points:
            stat = self.POTENTIALS[self.selected][0]
            self.potential_points -= 1
            if stat == "hp":
                player.max_hp += 10
                player.hp += 10
                player.stats["hp"] = player.max_hp
            elif stat == "speed":
                player.stats["speed"] += 10
                player.speed = player.stats["speed"]
            else:
                player.stats[stat] += 1
        elif self.tab == 4:
            gear = self.GEAR[self.selected]
            slot = gear["slot"]
            self.equipped[slot] = None if self.equipped[slot] == gear["name"] else gear["name"]
            self.apply_equipment(player)
        elif self.tab == 5:
            self.open = False
            self._close_dialog()

    def draw(self, screen, player):
        if not self.open:
            return
        shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 170))
        screen.blit(shade, (0, 0))
        panel = pygame.Rect(150, 70, 980, 580)
        pygame.draw.rect(screen, (32, 38, 52), panel, border_radius=12)
        pygame.draw.rect(screen, (194, 164, 105), panel, 3, border_radius=12)
        font = pygame.font.SysFont("segoeui", 21)
        small = pygame.font.SysFont("segoeui", 17)
        self.tab_rects = []
        for i, name in enumerate(self.TABS):
            rect = pygame.Rect(170 + i * 158, 90, 150, 48)
            self.tab_rects.append(rect)
            pygame.draw.rect(screen, (112, 83, 53) if i == self.tab else (55, 64, 79), rect, border_radius=6)
            screen.blit(small.render(name, True, (255, 255, 255)), (rect.x + 10, rect.y + 11))
        if self.tab == 0:
            self._draw_items(screen, font, small)
        else:
            screen.blit(small.render("←/→ chọn mục   ↑/↓ chọn dòng   Enter xác nhận   F1/Esc đóng", True, (210, 215, 225)), (190, 155))
            self._draw_other_tab(screen, player, font)
        if self.notification and pygame.time.get_ticks() < self.notification_until:
            message = small.render(self.notification, True, (255, 235, 170))
            rect = pygame.Rect(350, 590, 580, 38)
            pygame.draw.rect(screen, (100, 48, 38), rect, border_radius=5)
            screen.blit(message, (rect.x + 12, rect.y + 9))

    def _draw_items(self, screen, font, small):
        screen.blit(small.render("Chọn ô để xem thông tin và thao tác với vật phẩm.", True, (210, 215, 225)), (190, 155))
        self.slot_rects = []
        for index in range(self.COLUMNS * self.ROWS):
            col, row = index % self.COLUMNS, index // self.COLUMNS
            rect = pygame.Rect(190 + col * 96, 200 + row * 60, 88, 52)
            self.slot_rects.append(rect)
            color = (73, 87, 105) if index == self.selected else (45, 52, 66)
            pygame.draw.rect(screen, color, rect, border_radius=5)
            pygame.draw.rect(screen, (194, 164, 105), rect, 1, border_radius=5)
            if index < len(self.items):
                stack = self.items[index]
                definition = ITEM_DEFINITIONS[stack["id"]]
                icon_path = definition.get("icon")
                if icon_path and os.path.isfile(icon_path):
                    self._draw_icon(screen, icon_path, (rect.x + 8, rect.y + 8), (36, 36))
                label = small.render(str(stack["quantity"]), True, (255, 255, 255))
                screen.blit(label, (rect.right - label.get_width() - 5, rect.bottom - label.get_height() - 3))
        if self.item_detail is not None and self.item_detail < len(self.items):
            self._draw_item_detail(screen, font, small)
        if self.quantity_mode:
            self._draw_quantity_prompt(screen, font, small)

    def _draw_item_detail(self, screen, font, small):
        item = self.items[self.item_detail]
        definition = ITEM_DEFINITIONS[item["id"]]
        rect = pygame.Rect(700, 200, 390, 400)
        pygame.draw.rect(screen, (45, 52, 66), rect, border_radius=8)
        name = definition.get("name", item["id"])
        screen.blit(font.render(name, True, (255, 240, 205)), (rect.x + 18, rect.y + 18))
        screen.blit(small.render(f"Số lượng: {item['quantity']}", True, (230, 230, 230)), (rect.x + 18, rect.y + 60))
        screen.blit(small.render("Có thể sử dụng" if definition.get("usable") else "Không thể sử dụng", True,
                                 (145, 225, 160) if definition.get("usable") else (255, 170, 150)), (rect.x + 18, rect.y + 90))
        self._draw_wrapped(screen, definition.get("description", ""), small, (rect.x + 18, rect.y + 130), 350)
        self.use_rect = pygame.Rect(rect.x + 18, rect.y + 290, 105, 42)
        self.drop_rect = pygame.Rect(rect.x + 137, rect.y + 290, 105, 42)
        self.cancel_rect = pygame.Rect(rect.x + 256, rect.y + 290, 105, 42)
        for i, (button, label) in enumerate(((self.use_rect, "Sử dụng"), (self.drop_rect, "Vứt bỏ"), (self.cancel_rect, "Đóng"))):
            pygame.draw.rect(screen, (112, 83, 53) if self.item_action == i else (65, 75, 91), button, border_radius=5)
            screen.blit(small.render(label, True, (255, 255, 255)), (button.x + 10, button.y + 12))

    def _draw_quantity_prompt(self, screen, font, small):
        shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 120))
        screen.blit(shade, (0, 0))
        rect = pygame.Rect(390, 245, 500, 220)
        pygame.draw.rect(screen, (38, 45, 59), rect, border_radius=8)
        screen.blit(font.render("Nhập số lượng muốn sử dụng", True, (255, 240, 205)), (rect.x + 24, rect.y + 24))
        item = self._selected_item()
        available = item["quantity"] if item else 0
        screen.blit(small.render(f"Có sẵn: {available}", True, (225, 225, 225)), (rect.x + 24, rect.y + 68))
        input_rect = pygame.Rect(rect.x + 24, rect.y + 105, 210, 42)
        pygame.draw.rect(screen, (24, 29, 39), input_rect, border_radius=4)
        screen.blit(font.render(self.quantity_text or "0", True, (255, 255, 255)), (input_rect.x + 12, input_rect.y + 6))
        self.quantity_ok_rect = pygame.Rect(rect.x + 265, rect.y + 105, 95, 42)
        self.quantity_cancel_rect = pygame.Rect(rect.x + 370, rect.y + 105, 95, 42)
        for button, label in ((self.quantity_ok_rect, "Dùng"), (self.quantity_cancel_rect, "Hủy")):
            pygame.draw.rect(screen, (75, 105, 80) if label == "Dùng" else (80, 65, 65), button, border_radius=5)
            screen.blit(small.render(label, True, (255, 255, 255)), (button.x + 22, button.y + 12))

    def _draw_other_tab(self, screen, player, font):
        rows = []
        if self.tab == 1:
            small = pygame.font.SysFont("segoeui", 17)
            screen.blit(small.render(f"Điểm kỹ năng: {self.skill_points}", True, (235, 205, 135)), (190, 178))
            self.skill_row_rects = []
            for index, skill in enumerate(self.SKILLS):
                rect = pygame.Rect(190, 210 + index * 84, 330, 70)
                self.skill_row_rects.append(rect)
                pygame.draw.rect(screen, (73, 87, 105) if index == self.selected_skill else (45, 52, 66), rect, border_radius=6)
                pygame.draw.rect(screen, (194, 164, 105), rect, 1, border_radius=6)
                self._draw_icon(screen, skill["icon"], (rect.x + 10, rect.y + 10), (48, 48))
                screen.blit(small.render(skill["name"], True, (255, 245, 220)), (rect.x + 70, rect.y + 23))

            skill = self.SKILLS[self.selected_skill]
            name = skill["name"]
            level = self.skill_levels[name]
            multiplier = skill["multiplier"] + (level - 1) * 0.2
            cooldown = max(1, skill["cooldown"] - (level - 1) * 0.2)
            self.skill_action_rects = []
            if self.skill_detail_open:
                detail = pygame.Rect(550, 210, 540, 300)
                pygame.draw.rect(screen, (45, 52, 66), detail, border_radius=8)
                self._draw_icon(screen, skill["icon"], (detail.x + 20, detail.y + 20), (72, 72))
                screen.blit(font.render(name, True, (255, 240, 205)), (detail.x + 110, detail.y + 24))
                info = [skill["description"], f"Sát thương: {multiplier:.1f}x công kích",
                        f"Cooldown: {cooldown:.1f} giây", f"Cấp độ: {level}/10",
                        f"Tiêu hao: {skill['cost']} MP"]
                for line, text in enumerate(info):
                    screen.blit(small.render(text, True, (225, 225, 225)), (detail.x + 24, detail.y + 112 + line * 31))
            self.skill_action_rects = []
            if self.skill_detail_open and self.skill_actions_open:
                self.skill_action_rects = [pygame.Rect(565 + i * 165, 535, 150, 44) for i in range(3)]
                for i, (rect, label) in enumerate(zip(self.skill_action_rects, ("Cộng", "Gán", "Đóng"))):
                    pygame.draw.rect(screen, (112, 83, 53) if i == self.skill_action else (65, 75, 91), rect, border_radius=5)
                    screen.blit(small.render(label, True, (255, 255, 255)), (rect.x + 48, rect.y + 12))
            if self.assigning_skill:
                screen.blit(small.render(f"Chọn ô hotbar để gán {self.assigning_skill}.", True, (255, 230, 150)), (550, 590))
            elif not self.skill_detail_open:
                screen.blit(small.render("Chọn một kỹ năng để xem chi tiết và thao tác.", True, (205, 215, 225)), (550, 225))
            return
        elif self.tab == 2:
            rows = [f"{label}: {player.stats[stat]}" for stat, label in self.POTENTIALS]
            rows.append(f"Điểm tiềm năng còn: {self.potential_points}")
        elif self.tab == 3:
            rows = [f"Cấp {player.level} | EXP {player.experience}/{player.level * 100}",
                    f"HP {player.hp:.0f}/{player.max_hp} | MP {player.mp:.0f}/{player.max_mp}",
                    f"Tấn công {player.stats['attack'] + player.equipment_bonus['attack']} | Phòng thủ {player.stats['defense'] + player.equipment_bonus['defense']}",
                    f"Tỉ lệ chí mạng {(player.stats['critical_rate'] + player.equipment_bonus['critical_rate']):.0%} | Tốc độ {player.speed}",
                    f"Bạc: {player.currency}"]
        elif self.tab == 4:
            rows = [f"{gear['name']} ({gear['slot']}) — {'Đang dùng' if self.equipped[gear['slot']] == gear['name'] else 'Enter để trang bị'}" for gear in self.GEAR]
        else:
            rows = ["Chọn Enter hoặc nhấn Esc/F1 để đóng giao diện inventory."]
        for index, text in enumerate(rows):
            rect = pygame.Rect(190, 205 + index * 58, 900, 48)
            if index == self.selected and self.tab in (1, 2, 4):
                pygame.draw.rect(screen, (73, 87, 105), rect, border_radius=5)
            screen.blit(font.render(text, True, (245, 240, 225)), (rect.x + 14, rect.y + 8))

    def _draw_icon(self, screen, path, pos, size):
        if path not in self.icon_cache:
            image = pygame.image.load(path).convert_alpha()
            self.icon_cache[path] = pygame.transform.smoothscale(image, size)
        screen.blit(self.icon_cache[path], pos)

    @staticmethod
    def _draw_wrapped(screen, text, font, pos, max_width):
        words = text.split()
        lines, line = [], ""
        for word in words:
            candidate = f"{line} {word}".strip()
            if font.size(candidate)[0] > max_width and line:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
        for index, value in enumerate(lines):
            screen.blit(font.render(value, True, (225, 225, 225)), (pos[0], pos[1] + index * 25))
