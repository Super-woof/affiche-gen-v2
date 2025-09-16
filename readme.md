## Build :
```powershell
pip install pyinstaller
pyinstaller --onefile --noconsole --icon "./assets/F9.ico" --clean --add-data "./assets/*;assets/" --add-data "./build-assets;." --name "AfficheFk" "./src/main.py" 
```

série : switch -> bouge le logo

bug rendu txt "Bonus - La Dernière/ Bataille d'Onizuka" (pos du slash)