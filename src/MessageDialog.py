import customtkinter

class MessageDialog:
    def __init__(self, parent, message: str):
        self.top = customtkinter.CTkToplevel(parent)
        self.top.title("Information")
        self.top.resizable(False, False)
        self.top.grid_columnconfigure(0, weight=1)
        self.top.grid_rowconfigure(0, weight=1)
        self.text = customtkinter.CTkLabel(self.top, text=message, font=customtkinter.CTkFont(size=14, weight="bold"))
        self.text.grid(row=0, column=0, pady=15, padx=15, sticky="nsew")
        self.top.geometry(f"0+0")
        
        # Create the text box and insert the list items
        # self.text = customtkinter.CTkTextbox(self.top, font=customtkinter.CTkFont(size=14, weight="bold"))
        # for file in files_path:
        #     self.text.insert(customtkinter.END, file + '\n')
        
        # Create the OK button
        self.button_ok = customtkinter.CTkButton(self.top, text="OK", command=self.ok)
        self.button_ok.grid(row=1, column=0, sticky="nsew")
            
    def ok(self):
        self.top.destroy()
        
    def wait_window(self):
        self.top.wait_window()