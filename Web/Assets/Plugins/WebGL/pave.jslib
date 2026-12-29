mergeInto(LibraryManager.library,{ PavePhone:function(){ return window.pavePhone?1:0; }, PaveSafe:function(i){ var s=window.paveSafe?window.paveSafe():[0,0,0,0]; return s[i]||0; } });
