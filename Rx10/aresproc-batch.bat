forfiles /c "cmd /c if @ext==\"\" echo @FILE && cmd /c if @ext==\"\" aresproc.exe @FILE"
pause