import customtkinter as ctk
import os
from PIL import Image
from config import COLORS, SHOP_BACKGROUNDS_DIR, SHOP_ITEMS_DIR, SHOP_SOUNDS_DIR, BACKGROUND_PRICE, ITEM_PRICE, SOUND_PRICE

class ShopWindow(ctk.CTkToplevel):
    def __init__(self, parent, data, save_func, on_item_changed=None):
        super().__init__(parent)
        self.title("🛍️ Cửa Hàng")
        self.geometry("600x700")
        self.resizable(False, False)
        self.configure(fg_color=COLORS['bg'])
        
        self.data = data
        self.save_func = save_func
        self.on_item_changed = on_item_changed
        
        # Center window on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (600 // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (700 // 2)
        self.geometry(f"+{x}+{y}")
        
        self.setup_ui()

    def setup_ui(self):
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # ========== Header với Coin Counter ==========
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=20)

        ctk.CTkLabel(header, text="Cửa Hàng", 
                     font=("Segoe UI", 18, "bold"), text_color=COLORS['text']).pack(side="left")

        # Coin display
        self.coin_label = ctk.CTkLabel(header, text="💰 0", 
                                       font=("Segoe UI", 14, "bold"), 
                                       text_color=COLORS['primary'])
        self.coin_label.pack(side="right")
        self.update_coin_display()

        # ========== Tab Buttons ==========
        tab_frame = ctk.CTkFrame(self, fg_color="transparent")
        tab_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 15))
        tab_frame.grid_columnconfigure(0, weight=1)
        tab_frame.grid_columnconfigure(1, weight=1)
        
        self.current_tab = "items"
        
        self.btn_items = ctk.CTkButton(tab_frame, text="🎁 Vật Phẩm", height=40, corner_radius=12,
                                       fg_color=COLORS['primary'], text_color="white",
                                       command=self.show_items_tab)
        self.btn_items.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        
        self.btn_sound = ctk.CTkButton(tab_frame, text="🎵 Âm Thanh", height=40, corner_radius=12,
                                      fg_color=COLORS['text_sub'], text_color="white",
                                      command=self.show_sound_tab)
        self.btn_sound.grid(row=0, column=1, sticky="ew", padx=(5, 0))

        # ========== Content Area ==========
        self.content = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.content.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.content.grid_columnconfigure(0, weight=1)
        
        self.render_items_tab()

    def show_items_tab(self):
        self.current_tab = "items"
        self.btn_items.configure(fg_color=COLORS['primary'])
        self.btn_sound.configure(fg_color=COLORS['text_sub'])
        self.render_items_tab()

    def show_sound_tab(self):
        self.current_tab = "sound"
        self.btn_items.configure(fg_color=COLORS['text_sub'])
        self.btn_sound.configure(fg_color=COLORS['primary'])
        self.render_sound_tab()

    def render_items_tab(self):
        """Hiển thị tab vật phẩm"""
        for w in self.content.winfo_children():
            w.destroy()
        
        # Kiểm tra folder
        if not os.path.exists(SHOP_ITEMS_DIR):
            os.makedirs(SHOP_ITEMS_DIR)
            return
        
        items = [f for f in os.listdir(SHOP_ITEMS_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.avif'))]
        
        if not items:
            placeholder = ctk.CTkFrame(self.content, fg_color=COLORS['input_bg'], corner_radius=16)
            placeholder.pack(fill="both", expand=True, padx=5, pady=5)
            ctk.CTkLabel(placeholder, text="🎁 VẬT PHẨM", font=("Segoe UI", 14, "bold"), 
                         text_color=COLORS['text']).pack(pady=20)
            ctk.CTkLabel(placeholder, text="Không có vật phẩm nào", font=("Segoe UI", 12), 
                         text_color=COLORS['text_sub']).pack(pady=(0, 20))
            return
        
        # Render items
        for item_file in items:
            item_id = os.path.splitext(item_file)[0]
            item_path = os.path.join(SHOP_ITEMS_DIR, item_file)
            
            card = ctk.CTkFrame(self.content, fg_color=COLORS['input_bg'], corner_radius=12)
            card.pack(fill="x", pady=8, padx=5)
            
            # Preview ảnh
            try:
                img = Image.open(item_path)
                img_resized = img.resize((80, 80))
                photo = ctk.CTkImage(light_image=img_resized, size=(80, 80))
                
                img_label = ctk.CTkLabel(card, image=photo, text="")
                img_label.image = photo
                img_label.pack(side="left", padx=12, pady=12)
            except:
                ctk.CTkLabel(card, text="❌", font=("Arial", 40)).pack(side="left", padx=12, pady=12)
            
            # Info
            info_frame = ctk.CTkFrame(card, fg_color="transparent")
            info_frame.pack(side="left", fill="both", expand=True, padx=10)
            
            ctk.CTkLabel(info_frame, text=item_file, font=("Segoe UI", 12, "bold"), 
                         text_color=COLORS['text']).pack(anchor="w")
            
            # Price and button
            bottom_frame = ctk.CTkFrame(card, fg_color="transparent")
            bottom_frame.pack(side="right", padx=12, pady=12)
            
            owned_items = self.data.get('shop', {}).get('owned_items', [])
            is_owned = item_id in owned_items
            is_active = self.data.get('shop', {}).get('current_item') == item_id
            
            if is_owned:
                if is_active:
                    ctk.CTkLabel(bottom_frame, text="✅ Đang dùng", font=("Segoe UI", 11, "bold"), 
                                 text_color=COLORS['success']).pack()
                else:
                    ctk.CTkButton(bottom_frame, text="✓ Sử dụng", width=70, height=32, corner_radius=10,
                                 fg_color=COLORS['success'], hover_color=COLORS['success'],
                                 command=lambda iid=item_id: self.set_active_item(iid, "item")).pack()
            else:
                ctk.CTkLabel(bottom_frame, text=f"💰 {ITEM_PRICE}", font=("Segoe UI", 11, "bold"), 
                             text_color=COLORS['primary']).pack(pady=(0, 5))
                
                btn_state = "normal" if self.data['coins'] >= ITEM_PRICE else "disabled"
                btn_fg = COLORS['primary'] if btn_state == "normal" else COLORS['text_sub']
                
                ctk.CTkButton(bottom_frame, text="MUA", width=60, height=32, corner_radius=10,
                             fg_color=btn_fg, hover_color=COLORS['primary_hover'] if btn_state == "normal" else btn_fg,
                             state=btn_state,
                             command=lambda iid=item_id, cost=ITEM_PRICE: self.buy_shop_item(iid, cost, "item")).pack()

    def render_sound_tab(self):
        """Hiển thị tab âm thanh"""
        for w in self.content.winfo_children():
            w.destroy()
        
        # Kiểm tra folder
        if not os.path.exists(SHOP_SOUNDS_DIR):
            os.makedirs(SHOP_SOUNDS_DIR)
            return
        
        sounds = [f for f in os.listdir(SHOP_SOUNDS_DIR) if f.lower().endswith(('.mp3', '.wav', '.ogg', '.flac'))]
        
        if not sounds:
            placeholder = ctk.CTkFrame(self.content, fg_color=COLORS['input_bg'], corner_radius=16)
            placeholder.pack(fill="both", expand=True, padx=5, pady=5)
            ctk.CTkLabel(placeholder, text="🎵 ÂM THANH", font=("Segoe UI", 14, "bold"), 
                         text_color=COLORS['text']).pack(pady=20)
            ctk.CTkLabel(placeholder, text="Không có âm thanh nào", font=("Segoe UI", 12), 
                         text_color=COLORS['text_sub']).pack(pady=(0, 20))
            return
        
        # Render sounds
        for sound_file in sounds:
            sound_id = os.path.splitext(sound_file)[0]
            
            card = ctk.CTkFrame(self.content, fg_color=COLORS['input_bg'], corner_radius=12)
            card.pack(fill="x", pady=8, padx=5)
            
            # Icon
            ctk.CTkLabel(card, text="🎵", font=("Arial", 40)).pack(side="left", padx=12, pady=12)
            
            # Info
            info_frame = ctk.CTkFrame(card, fg_color="transparent")
            info_frame.pack(side="left", fill="both", expand=True, padx=10)
            
            ctk.CTkLabel(info_frame, text=sound_file, font=("Segoe UI", 12, "bold"), 
                         text_color=COLORS['text']).pack(anchor="w")
            
            # Price and button
            bottom_frame = ctk.CTkFrame(card, fg_color="transparent")
            bottom_frame.pack(side="right", padx=12, pady=12)
            
            owned_sounds = self.data.get('shop', {}).get('owned_sounds', [])
            is_owned = sound_id in owned_sounds
            is_active = self.data.get('shop', {}).get('current_sound') == sound_id
            
            if is_owned:
                if is_active:
                    ctk.CTkLabel(bottom_frame, text="✅ Đang dùng", font=("Segoe UI", 11, "bold"), 
                                 text_color=COLORS['success']).pack()
                else:
                    ctk.CTkButton(bottom_frame, text="✓ Sử dụng", width=70, height=32, corner_radius=10,
                                 fg_color=COLORS['success'], hover_color=COLORS['success'],
                                 command=lambda sid=sound_id: self.set_active_item(sid, "sound")).pack()
            else:
                ctk.CTkLabel(bottom_frame, text=f"💰 {SOUND_PRICE}", font=("Segoe UI", 11, "bold"), 
                             text_color=COLORS['primary']).pack(pady=(0, 5))
                
                btn_state = "normal" if self.data['coins'] >= SOUND_PRICE else "disabled"
                btn_fg = COLORS['primary'] if btn_state == "normal" else COLORS['text_sub']
                
                ctk.CTkButton(bottom_frame, text="MUA", width=60, height=32, corner_radius=10,
                             fg_color=btn_fg, hover_color=COLORS['primary_hover'] if btn_state == "normal" else btn_fg,
                             state=btn_state,
                             command=lambda sid=sound_id, cost=SOUND_PRICE: self.buy_shop_item(sid, cost, "sound")).pack()

    def update_coin_display(self):
        self.coin_label.configure(text=f"💰 {self.data['coins']}")

    def buy_shop_item(self, item_id, cost, item_type="item"):
        """Mua item từ shop"""
        if self.data['coins'] >= cost:
            self.data['coins'] -= cost
            
            # Khởi tạo shop data nếu chưa có
            if 'shop' not in self.data:
                self.data['shop'] = {
                    'current_item': None,
                    'current_sound': None,
                    'owned_items': [],
                    'owned_sounds': []
                }
            
            # Thêm vào danh sách sở hữu theo loại
            if item_type == "item":
                if item_id not in self.data['shop']['owned_items']:
                    self.data['shop']['owned_items'].append(item_id)
                self.data['shop']['current_item'] = item_id
            elif item_type == "sound":
                if item_id not in self.data['shop']['owned_sounds']:
                    self.data['shop']['owned_sounds'].append(item_id)
                self.data['shop']['current_sound'] = item_id
            
            self.save_func()
            self.update_coin_display()
            
            # Gọi callback để cập nhật UI
            if self.on_item_changed:
                self.on_item_changed()
            
            # Re-render tab hiện tại
            if self.current_tab == "items":
                self.render_items_tab()
            else:
                self.render_sound_tab()

    def update_coins_from_timer(self, coins):
        """Được gọi từ main.py khi timer hoàn thành"""
        self.update_coin_display()

    def set_active_item(self, item_id, item_type):
        """Set item làm active"""
        if 'shop' not in self.data:
            self.data['shop'] = {
                'current_item': None,
                'current_sound': None,
                'owned_items': [],
                'owned_sounds': []
            }
        
        if item_type == "item":
            self.data['shop']['current_item'] = item_id
        elif item_type == "sound":
            self.data['shop']['current_sound'] = item_id
        
        self.save_func()
        if self.on_item_changed:
            self.on_item_changed()
        
        # Re-render tab hiện tại
        if self.current_tab == "items":
            self.render_items_tab()
        else:
            self.render_sound_tab()
