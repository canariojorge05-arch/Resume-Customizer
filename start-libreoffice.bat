@echo off
echo Starting LibreOffice Headless Service...
cd "C:\Program Files\LibreOffice\program"
soffice --headless --invisible --nocrashreport --nodefault --nofirststartwizard --nologo --norestore --accept="socket,host=localhost,port=8080;urp;StarOffice.ServiceManager"
pause
