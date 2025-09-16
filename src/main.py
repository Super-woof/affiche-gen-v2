from random import randint
import customtkinter as CTk
from resource_path import resource_path
from configLoader import *
from PIL import Image, ImageTk, ImageGrab
from affiche_build import *
from MessageDialog import MessageDialog
import os
import constants
import logging

logger = setup_logger()

CTk.set_appearance_mode("dark")

class Event:
    def __init__(self, x, y):
        self.x = x
        self.y = y
class Window(CTk.CTk):
    image: Image
    logo: Image
    logo_path: str = ""
    poster_path: str = None
    fontPath = resource_path("assets/Orbitron-Bold.ttf")
    logoScale = 1
    textScale = 1
    xyText = (None, None)
    xyLogo = (None, None)
    xLogoFK = None
    logoFSide = ("Haut", "Bas")
    updating_logo = False

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title("Affiche Série Gen")
        self.geometry("500+100")
        self.iconbitmap(resource_path("assets/F9.ico"))
        self.resizable(False, False)
        self.setting_tab()
        self.refresh_config_combo_box()

    def switch_font(self):
        self.fontPath = resource_path("assets/arial-unicode-ms-bold.ttf") if self.fontPath == resource_path("assets/Orbitron-Bold.ttf") else resource_path("assets/Orbitron-Bold.ttf")
        try:
            self.show_text()
        except Exception:
            pass

    def resetParams(self):
        self.logoScale = 1
        self.textScale = 1
        self.fontPath = resource_path("assets/Orbitron-Bold.ttf")
        self.xyText = (None, None)
        self.xyLogo = (None, None)
        self.xLogoFK = None
        self.logoFSide = ("Haut", "Bas")
        self.side.set("Haut")
        self.logo_label.configure(text=f"Logo : {round(1, 2)}")
        self.txt_label.configure(text=f"Texte : {round(1, 2)}")
        self.bordure_label.configure(text=f"Bordure : {round(0, 2)}")
        self.border_slider.set(0)
        self.border_slider.configure(state="disabled")
        self.txt_image = None
        self.txt_input.delete("1.0", "end")
        # self.txt_input.configure(placeholder_text="Texte, mettre un '/' pour retour à la ligne (Optionnel)")

    def ask_logo_file(self):
        path = CTk.filedialog.askopenfilename(initialdir=os.curdir if self.poster_path is None else os.path.join(self.poster_path, os.path.pardir), filetypes=[("Image Files", "*.png *.jpg")])
        if not path:
            return
        self.logo_path = path
        logger.info(self.logo_path)
        self.render_image()

    def ask_poster_folder(self):
        path = CTk.filedialog.askdirectory(initialdir=os.curdir if self.logo_path == "" else os.path.dirname(self.logo_path))
        if not path:
            return
        self.poster_path = path
        self.imagesFiles = [file for file in os.listdir(self.poster_path) if file.endswith(".jpg") or file.endswith(".png")]
        logger.info(self.imagesFiles)
        if not self.imagesFiles:
            infoDialog = MessageDialog(self, "Le dossier ne contient pas d'images")
            infoDialog.wait_window()
            return
        
        self.resetParams()
        self.render_image()
        self.refresh_config_combo_box()

    def send_save(self):

        if self.config_combo_box.get().strip() == "":
            infoDialog = MessageDialog(self, "Veuillez entrer un nom de configuration")
            infoDialog.wait_window()
            return

        save_param = {
            "type": "Film" if self.image.width > self.image.height else "Série",
            "name": self.config_combo_box.get().strip().replace(" - Film", "").replace(" - Série", ""),
            "logo_path" : self.logo_path,
            "logo_pos": self.xyLogo,
            "logo_scale": self.logoScale,
            "text_pos": self.xyText,
            "text_scale": self.textScale,
            "logoFK_pos": self.xLogoFK,
            "border": int(self.border_slider.get()),
            "side": self.side.get(),
            "poster_path": self.poster_path
        }

        save_config_json(save_param)
        self.refresh_config_combo_box()

    def refresh_config_combo_box(self):
        self.config_combo_box.set("")

        if not self.poster_path:
            config_list = [f"{name} - Film" for name in get_config_names("Film")]
            config_list.extend([f"{name} - Série" for name in get_config_names("Série")])
            self.config_combo_box.configure(values=config_list)
        else:
            self.config_combo_box.configure(values=get_config_names("Film" if self.image.width > self.image.height else "Série"))

    def load_config(self, name):
        if self.poster_path is None:
            config = get_config("Film" if name.endswith("Film") else "Série", name.replace(" - Film", "").replace(" - Série", ""))
        else:
            config = get_config("Film" if self.image.width > self.image.height else "Série", name.replace(" - Film", "").replace(" - Série", ""))

        if config == {}:
            infoDialog = MessageDialog(self, "Impossible de charger la configuration")
            self.refresh_config_combo_box()
            infoDialog.wait_window()
            return

        self.resetParams()
        self.logoScale = config["logo_scale"]
        self.textScale = config["text_scale"]
        self.xyText = config["text_pos"]
        self.xyLogo = config["logo_pos"]
        self.xLogoFK = config["logoFK_pos"]
        self.logoFSide = ("Haut", "Bas") if config["side"] == "Haut" or config["side"] == "Bas" else ("Gauche", "Droite")
        self.side.set(config["side"])
        self.border_slider.set(config["border"])
        self.border_slider.configure(state="normal")
        self.logo_path = config["logo_path"]
        self.logo_label.configure(text=f"Logo : {round(self.logoScale, 2)}")
        self.txt_label.configure(text=f"Texte : {round(self.textScale, 2)}")

        if "poster_path" in config.keys():
            self.poster_path = config["poster_path"]
            self.imagesFiles = [file for file in os.listdir(self.poster_path) if file.endswith(".jpg") or file.endswith(".png")]
            logger.info(self.imagesFiles)
            if not self.imagesFiles:
                infoDialog = MessageDialog(self, "Le dossier de la config ne contient pas d'images")
                infoDialog.wait_window()
        self.render_image()

    def setting_tab(self):
        setting_tab = CTk.CTkFrame(self, width=200, height=200)
        setting_tab.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        setting_tab.grid_columnconfigure(1, weight=1)

        logo_folder_but = CTk.CTkButton(setting_tab, text="Sélection Logo", font=CTk.CTkFont(weight="bold"), command=self.ask_logo_file)
        logo_folder_but.grid(row=0, column=0, padx=5, pady=10, sticky="nsew")

        poster_folder_but = CTk.CTkButton(setting_tab, text="Dossier des Affiches", font=CTk.CTkFont(weight="bold"), command=self.ask_poster_folder)
        poster_folder_but.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")

        config_frame = CTk.CTkFrame(setting_tab)
        config_frame.grid(row=2, column=0, padx=5, pady=5, sticky="nsew")

        config_label = CTk.CTkLabel(config_frame, text="Configurations", font=CTk.CTkFont(weight="bold"))
        config_label.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        self.config_combo_box = CTk.CTkComboBox(config_frame, values=[""], font=CTk.CTkFont(weight="bold"), dropdown_font=CTk.CTkFont(weight="bold"), command=self.load_config)
        self.config_combo_box.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        self.config_combo_box.set("Charger une config")

        but_conf_frame = CTk.CTkFrame(config_frame)
        but_conf_frame.grid(row=2, column=0, padx=5, pady=5, sticky="nsew")

        save_config_but = CTk.CTkButton(but_conf_frame, text="Sauve", width=70, font=CTk.CTkFont(weight="bold"), fg_color="green", command=self.send_save)
        save_config_but.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        delete_config_but = CTk.CTkButton(but_conf_frame, text="Suppr", width=70, font=CTk.CTkFont(weight="bold"), fg_color="red", command=lambda : (delete_config_json(self.config_combo_box.get(), "Film" if self.image.width > self.image.height else "Série"), self.refresh_config_combo_box()))
        delete_config_but.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

        reinit_button = CTk.CTkButton(setting_tab, text="Réinitialiser", font=CTk.CTkFont(weight="bold"), command=lambda : self.render_image(True))
        reinit_button.grid(row=3, column=0, padx=5, pady=10, sticky="nsew")

        logo_text_param_frame = CTk.CTkFrame(setting_tab)
        logo_text_param_frame.grid(row=4, column=0, padx=5, pady=5, sticky="nsew")

        logo_size_slider = CTk.CTkSlider(logo_text_param_frame, from_=0.1, to=2, number_of_steps=38, orientation="vertical", height=120, command=self.resize_logo)
        logo_size_slider.grid(row=1, column=0, padx=5, pady=5, sticky="ns")
        logo_size_slider.set(1)
        
        self.txt_size_slider = CTk.CTkSlider(logo_text_param_frame, from_=0.1, to=2, number_of_steps=38, orientation="vertical", height=120, command=self.resize_text)
        self.txt_size_slider.grid(row=1, column=1, padx=5, pady=5, sticky="ns")
        self.txt_size_slider.set(1)

        self.logo_label = CTk.CTkLabel(logo_text_param_frame, text=f"Logo : {round(logo_size_slider.get(), 2)}", font=CTk.CTkFont(weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        self.txt_label = CTk.CTkLabel(logo_text_param_frame, text=f"Texte : {round(self.txt_size_slider.get(), 2)}", font=CTk.CTkFont(weight="bold"))
        self.txt_label.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

        center_logo = CTk.CTkButton(logo_text_param_frame, text="Centrer", width=80, font=CTk.CTkFont(weight="bold"), command=lambda : self.move_logo(Event(int(self.image_preview.image.width() / 2), self.xyLogo[1])))
        center_logo.grid(row=2, column=0, padx=1, pady=1, sticky="")

        center_text = CTk.CTkButton(logo_text_param_frame, text="Centrer", width=80, font=CTk.CTkFont(weight="bold"), command=lambda : self.move_text(Event(int(self.image_preview.image.width() / 2), self.xyText[1])))
        center_text.grid(row=2, column=1, padx=5, pady=5, sticky="")


        self.border_slider = CTk.CTkSlider(setting_tab, width=160, from_=0, to=10, number_of_steps=10, command=lambda _ : self.show_text())
        self.border_slider.grid(row=6, column=0, padx=5, pady=5, sticky="")
        self.border_slider.set(0)

        self.bordure_label = CTk.CTkLabel(setting_tab, text=f"Bordure : {round(self.border_slider.get(), 2)}", font=CTk.CTkFont(weight="bold"))
        self.bordure_label.grid(row=5, column=0, padx=5, pady=5, sticky="nsew")

        switch_frame = CTk.CTkFrame(setting_tab)
        switch_frame.grid(row=7, column=0, padx=5, pady=5, sticky="nsew")
        
        name_label = CTk.CTkLabel(switch_frame, text="Vignette", font=CTk.CTkFont(weight="bold"))
        name_label.grid(row=0, column=0)

        self.side = CTk.StringVar(value=self.logoFSide[0])
        vigette_switch = CTk.CTkSwitch(switch_frame, width=80, textvariable=self.side, font=CTk.CTkFont(weight="bold"), command=lambda : (self.side.set(self.logoFSide[0] if self.side.get() == self.logoFSide[1] else self.logoFSide[1]), self.move_FKlogo(Event(self.xLogoFK, 0)), self.switch_logo()))
        vigette_switch.grid(row=1, column=0, padx=(8, 5), pady=5, sticky="nsew")

        vigette_center = CTk.CTkButton(switch_frame, text="Centrer", width=70, font=CTk.CTkFont(weight="bold"), command=lambda : self.center_vigette())
        vigette_center.grid(row=1, column=1, pady=5, sticky="nsew")

        font_switch = CTk.CTkSwitch(setting_tab, width=80, text="Arial (compatibilité)", font=CTk.CTkFont(weight="bold"), command=self.switch_font)
        font_switch.grid(row=8, column=0, padx=5, pady=(10, 10), sticky="nsew")

        save_button = CTk.CTkButton(setting_tab, text="Sauvegarder", font=CTk.CTkFont(weight="bold"), fg_color="green", command=self.save)
        save_button.grid(row=9, column=0, padx=5, pady=(10, 10), sticky="nsew")

        self.txt_input = CTk.CTkTextbox(self, font=CTk.CTkFont(weight="bold"), height=20)
        self.txt_input.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")
        self.txt_input.bind("<KeyRelease>", lambda key : self.show_text(key))
        self.txt_input.line_count = 1

        self.setState = lambda state : (self.txt_input.configure(state=state), 
                                        reinit_button.configure(state=state), 
                                        logo_size_slider.configure(state=(state if state == "disabled" or self.logo_path else "disabled")), 
                                        self.txt_size_slider.configure(state=state), 
                                        center_logo.configure(state=state), 
                                        center_text.configure(state=state), 
                                        self.border_slider.configure(state=state), 
                                        vigette_switch.configure(state=state), 
                                        vigette_center.configure(state=state), 
                                        save_button.configure(state=(state if self.logo_path and self.poster_path and not self.imagesFiles[0].endswith("done.png") and self.imagesFiles[0] else "disabled")),
                                        name_label.configure(text_color="gray" if state == "disabled" else "White"),
                                        self.logo_label.configure(text_color="gray" if state == "disabled" or not self.logo_path else "White"),
                                        self.txt_label.configure(text_color="gray" if state == "disabled" else "White"),
                                        self.bordure_label.configure(text_color="gray" if state == "disabled" else "White"),
                                        self.border_slider.configure(button_color="gray" if state == "disabled" else ["#3B8ED0", "#1F6AA5"]),
                                        self.txt_size_slider.configure(button_color="gray" if state == "disabled" else ["#3B8ED0", "#1F6AA5"]),
                                        logo_size_slider.configure(button_color="gray" if state == "disabled" else ["#3B8ED0", "#1F6AA5"]),
                                        # self.config_combo_box.configure(state=state),
                                        # save_config_but.configure(state=state),
                                        # delete_config_but.configure(state=state),
                                        font_switch.configure(state=state)
                                    )
        self.setState("disabled")

    def render_image(self, reInit=False):
        self.reInit = reInit
        if not self.logo_path and not self.poster_path:
            infoDialog = MessageDialog(self, "Sélectionner au moins un logo ou un dossier d'affiches")
            infoDialog.wait_window()
            return
        try:
            self.image = renderImage(os.path.join(self.poster_path, self.imagesFiles[0]))
        except Exception:
            self.image = Image.new("RGB", (640, 640), "gray")

        self.preview_image()
        # if self.logo:
        if self.logo_path != "":
            try:
                self.logo = loadBaseImage(self.logo_path)
            except Exception:
                infoDialog = MessageDialog(self, "Impossible de charger le logo")
                infoDialog.wait_window()
                self.logo = Image.new("RGB", (640, 640), "blue")

            self.preview_logo()

        self.setState("normal")
        try:
            if self.image.width > self.image.height:
                self.txt_input.delete("1.0", "end")
                self.txt_input.insert("1.0", self.imagesFiles[0][:-4])
                self.FKLogo = loadBaseImage(resource_path("assets/logo.png"))
                self.logoFSide = ("Gauche", "Droite")
            else:
                self.FKLogo = loadBaseImage(resource_path("assets/logoFK.png"))
                self.logoFSide = ("Haut", "Bas")

            self.addFKLogo()
        except Exception as e:
            logger.info(e)
            
        self.show_text()

    def show_text(self, key=None):

        text = self.txt_input.get("1.0", "end-1c")
        lines = text.split("\n")  
        line_count = len(lines)

        # print(f"Number of lines: {line_count}")

        if line_count > 2 or (line_count > 1 and '/' in text):
            self.txt_input.delete("end-1c")  
            lines = lines[0:2] 
            line_count = len(lines)  

        if self.txt_input.line_count != line_count:
            self.txt_input.line_count = line_count
            self.txt_input.configure(height=line_count * 25)

        try:
            self.image_preview.delete("txt")  
        except Exception:
            pass
        if not text:
            return
        
        text = text.strip().replace("\n", "/", 1)
        bottom_margin, pad = (0.70,15) if '/' in text and self.image.width > self.image.height else (0.50,5)

        if self.image.width > self.image.height:
            text = text.upper()

        self.txt_image = addShadow(text, self.fontPath, pad)
        self.txt_image = drawText(self.txt_image, text, self.fontPath, border=int(self.border_slider.get()), padding=pad)
        self.bordure_label.configure(text=f"Bordure : {int(self.border_slider.get())}")
       
        txt_image = ImageTk.PhotoImage(self.txt_image.resize((int(self.txt_image.size[0] * constants.TEXT_FACTOR * self.textScale), int(self.txt_image.size[1] * constants.TEXT_FACTOR * self.textScale))))

        if self.image.width > self.image.height: 
            self.xyText = (int(self.image_preview.image.width() / 2), int(self.image_preview.image.height() - txt_image.height() * bottom_margin) if self.xyText[1] is None else self.xyText[1])
        else:
            if self.xyText[0] is None or self.reInit:
                self.xyText = (int(self.image_preview.image.width() / 2), int(txt_image.height() / 2))

        self.image_preview.create_image(int((self.xyText[0] - txt_image.width() / 2)), int((self.xyText[1] - txt_image.height() * bottom_margin)), image=txt_image, anchor="nw", tags="txt")
        self.image_preview.txt_image = txt_image
        # Refresh the canvas
        self.image_preview.tag_bind("txt", "<B1-Motion>", self.move_text)
        self.image_preview.update()

    def move_text(self, event):
        if not self.txt_input.get("1.0", CTk.END).strip():
            return
        if self.image.width > self.image.height:
            event.x = self.image_preview.image.width() / 2

        self.image_preview.coords("txt", event.x - self.image_preview.txt_image.width() / 2, event.y - self.image_preview.txt_image.height() / 2)
        self.xyText = (event.x, event.y)
        self.image_preview.update()

    def resize_text(self, scale_factor):
        scale_factor = round(scale_factor, 2)
        self.textScale = scale_factor

        if not self.txt_input.get("1.0", CTk.END).strip():
            return
        try:
            self.image_preview.delete("txt") 
        except Exception:
            pass

        txt_image = ImageTk.PhotoImage(self.txt_image.resize((int(self.txt_image.size[0] * scale_factor * constants.TEXT_FACTOR ), int(self.txt_image.size[1] * scale_factor * constants.TEXT_FACTOR))))

        x = int(self.xyText[0] - txt_image.width() / 2)
        y = int(self.xyText[1] - txt_image.height() / 2)

        self.image_preview.create_image(x, y, image=txt_image, anchor="nw", tags="txt")
        self.image_preview.txt_image = txt_image

        self.txt_label.configure(text=f"Texte : {scale_factor}")

        self.image_preview.update()

    def resize_logo(self, scale_factor):
        scale_factor = round(scale_factor, 2)
        try:
            self.image_preview.delete("logo") 
        except Exception:
            pass

        h = int(self.image_preview.image.height() * constants.LOGO_FACTOR * scale_factor)
        w = int(self.logo.size[0] * (h / self.logo.size[1]))

        self.logoScale = scale_factor
        
        logo = ImageTk.PhotoImage(self.logo.resize((w, h)))

        x = int(self.xyLogo[0] - w / 2)
        y = int(self.xyLogo[1] - h / 2)

        self.image_preview.create_image(x, y, image=logo, anchor="nw", tags="logo")
        self.image_preview.logo = logo

        self.logo_label.configure(text=f"Logo : {scale_factor}")

        self.image_preview.update()


    def move_logo(self, event):
        # Update the logo position
        if not self.updating_logo:
            self.updating_logo = True
            self.xyLogo = (event.x, event.y)
            self.image_preview.coords("logo", event.x - self.image_preview.logo.width() / 2, event.y - self.image_preview.logo.height() / 2)
            self.image_preview.update()
            self.updating_logo = False

    def preview_logo(self):
        try:
            self.image_preview.delete("logo")  # Delete any previously added logo
        except Exception:
            pass
        
        h = int(self.image_preview.image.height() * constants.LOGO_FACTOR * self.logoScale)
        w = int(self.logo.size[0] * (h / self.logo.size[1]))

        x = int(self.image_preview.image.width() / 2 - w / 2)
        y = int(self.image_preview.image.height() / 2 - h / 2)

        if self.xyLogo[0] and not self.reInit:
            x, y = int(self.xyLogo[0] - w / 2), int(self.xyLogo[1] - h / 2)
        else:
            self.xyLogo = (int(self.image_preview.image.width() / 2), int(self.image_preview.image.height() / 2))

        # Add the logo to the preview image
        logo = ImageTk.PhotoImage(self.logo.resize((w, h)))
        self.image_preview.create_image(x, y, image=logo, anchor="nw", tags="logo")
        self.image_preview.logo = logo

        # Refresh the canvas
        self.image_preview.tag_bind("logo", "<B1-Motion>", self.move_logo)
        self.image_preview.update()

    def preview_image(self):
        # Convert the image to CTkImage
        if self.image.width > self.image.height:
            self.w = int(self.winfo_screenwidth() * 0.5)
            self.h = int(self.image.size[1] * self.w / self.image.size[0])
        else:
            self.h = int(self.winfo_screenheight() * 0.7)
            self.w = int(self.image.size[0] * self.h / self.image.size[1])

        resized_image = ImageTk.PhotoImage(self.image.resize((self.w, self.h)))
        try:
            self.image_preview.destroy()
        except Exception:
            pass

        self.image_preview = CTk.CTkCanvas(bg="black", highlightthickness=0, width=resized_image.width(), height=resized_image.height())
        self.image_preview.create_image(0, 0, image=resized_image, anchor="nw")
        self.image_preview.image = resized_image

        self.image_preview.grid(row=0, column=0, padx=5, pady=5)
        self.image_preview.update()

    def switch_logo(self):
        match self.side.get():                
            case "Gauche":
                if (self.xyLogo[0] < self.image_preview.image.width() / 2 and self.xyLogo[1] < self.image_preview.image.height() / 2):
                    self.image_preview.coords("logo", int(self.image_preview.image.width() - self.xyLogo[0] - self.image_preview.logo.width() / 2), self.xyLogo[1] - self.image_preview.logo.height() / 2)
                    self.xyLogo = (int(self.image_preview.image.width() - self.xyLogo[0]), self.xyLogo[1])
            case "Droite":
                if (self.xyLogo[0] > self.image_preview.image.width() / 2 and self.xyLogo[1] < self.image_preview.image.height() / 2):
                    self.image_preview.coords("logo", int(self.image_preview.image.width() - self.xyLogo[0] - self.image_preview.logo.width() / 2), self.xyLogo[1] - self.image_preview.logo.height() / 2)
                    self.xyLogo = (int(self.image_preview.image.width() - self.xyLogo[0]), self.xyLogo[1])
                

    def center_vigette(self):
        if self.image.width > self.image.height:
            return
        self.move_FKlogo(Event(int(self.image_preview.image.width() / 2), 0))

    def move_FKlogo(self, event):
        self.xLogoFK = event.x
        match self.side.get():
            case "Haut":
                self.image_preview.coords("FKlogo", int(event.x - self.image_preview.logoFK.width() / 2), 0)
            case "Bas":
                self.image_preview.coords("FKlogo", int(event.x - self.image_preview.logoFK.width() / 2), self.image_preview.image.height() - self.image_preview.logoFK.height())
            case "Gauche":
                self.image_preview.coords("FKlogo", int((35 / 1280) * self.image_preview.image.width()), 0)
                self.xLogoFK = int((35 / 1280) * self.image_preview.image.width() + self.image_preview.logoFK.width() / 2)
            case "Droite":
                self.image_preview.coords("FKlogo", int((1150 / 1280) * self.image_preview.image.width()), 0)
                self.xLogoFK = int((1150 / 1280) * self.image_preview.image.width() + self.image_preview.logoFK.width() / 2)
        self.image_preview.update()

    def addFKLogo(self):
        try:
            self.image_preview.delete("FKlogo")  # Delete any previously added logo
        except Exception:
            pass
        
        isFilm = self.image.width > self.image.height

        if isFilm:
            w = int(self.image_preview.image.width() * (90 / 1280))
            h = int(self.FKLogo.size[1] * w / self.FKLogo.size[0])
        else:
            w = int(self.image_preview.image.width() * 0.17)
            h = int(self.FKLogo.size[1] * w / self.FKLogo.size[0]) # int(self.image.size[0] * self.h / self.image.size[1])

        logoFK = ImageTk.PhotoImage(self.FKLogo.resize((w, h)))

        if not isFilm:
            if self.xLogoFK == None or self.reInit:
                self.xLogoFK = int(self.image_preview.image.width() / 2)
            
            x = int(self.xLogoFK - w / 2)
            y = int(0) if self.side.get() == "Haut" else int(self.image_preview.image.height() - h)
        else:
            if self.xLogoFK == None or self.reInit:
                self.xLogoFK = int((1150 / 1280) * self.image_preview.image.width() + w / 2)
                self.side.set("Droite")

            if self.xLogoFK < 500:
                pos = 35
                self.side.set("Gauche")
            else:
                pos = 1150
                self.side.set("Droite")
            
            x = int((pos / 1280) * self.image_preview.image.width())
            y = int(0)
        

        self.image_preview.create_image(x, y, image=logoFK, anchor="nw", tags="FKlogo")
        self.image_preview.logoFK = logoFK

        if not isFilm:
            self.image_preview.tag_bind("FKlogo", "<B1-Motion>", self.move_FKlogo)

        self.image_preview.update()
  

    def save(self):
        try:
            if not os.path.exists(os.path.join(self.poster_path, "RAW")):
                os.makedirs(os.path.join(self.poster_path, "RAW"))
            
            if not os.path.exists(os.path.join(self.poster_path, "PNG")):
                os.makedirs(os.path.join(self.poster_path, "PNG"))
            
            if not os.path.exists(os.path.join(self.poster_path, "WEBP")):
                os.makedirs(os.path.join(self.poster_path, "WEBP"))
        except Exception:
            pass
        
        logger.info("save " + str(self.side.get()))
        buildParams = {
            "posterPath": os.path.join(self.poster_path, self.imagesFiles[0]),
            "logoPath": self.logo_path,
            "logo_pos": self.xyLogo,
            "logo_scale": self.logoScale,
            "text": self.txt_input.get("1.0", CTk.END).strip().replace("\n", "/", 1),
            "text_pos": self.xyText,
            "text_scale": self.textScale,
            "logoFK_pos": self.xLogoFK,
            "border": int(self.border_slider.get()),
            "side": self.side.get(),
            "currentHeight": self.h,
            "fontPath": self.fontPath
        }

        capture = build_final(buildParams)
        if self.image.width > self.image.height:
            capture = capture.resize((1280, 720))

        try:
            capture.save(os.path.join(self.poster_path, "PNG", self.imagesFiles[0]), format="PNG")
            capture.save(os.path.join(self.poster_path, "WEBP", self.imagesFiles[0][:-4] + ".webp"), format="WEBP")
            os.rename(os.path.join(self.poster_path, self.imagesFiles[0]), os.path.join(self.poster_path, "RAW", self.imagesFiles[0]))
        except Exception as e:
            nb = 1
            while True:
                try:
                    capture.save(os.path.join(self.poster_path, "PNG", str(nb) + "_" + self.imagesFiles[0]), format="PNG")
                    capture.save(os.path.join(self.poster_path, "WEBP", str(nb) + "_" + self.imagesFiles[0][:-4] + ".webp"), format="WEBP")
                    os.rename(os.path.join(self.poster_path, self.imagesFiles[0]), os.path.join(self.poster_path, "RAW", str(nb) + "_" + self.imagesFiles[0]))
                    break
                except Exception as e:
                    nb += 1
                    pass

        clean_temp()

        self.imagesFiles.pop(0)
        self.imagesFiles = [file for file in os.listdir(self.poster_path) if file.endswith(".jpg") or file.endswith(".png")]

        if self.imagesFiles:
            self.render_image()
        else:
            infoDialog = MessageDialog(self, "Plus d'images à traiter")
            self.imagesFiles = [ resource_path("assets/done.png") ]
            self.render_image()
            self.setState("disabled")
            infoDialog.wait_window()
            

if __name__ == '__main__': 
    window = Window()
      
    window.mainloop()
    clean_temp()
    
    
    