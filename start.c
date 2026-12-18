#include <windows.h>
#include <wchar.h>
int WINAPI wWinMain(HINSTANCE i,HINSTANCE p,PWSTR args,int show){
 wchar_t dir[32768],cmd[]=L"runtime\\pythonw.exe main.py";
 if(!GetModuleFileNameW(NULL,dir,32768))return 1;
 *wcsrchr(dir,L'\\')=0;
 SetCurrentDirectoryW(dir);
 STARTUPINFOW si={sizeof(si)};
 PROCESS_INFORMATION pi;
 if(!CreateProcessW(L"runtime\\pythonw.exe",cmd,NULL,NULL,FALSE,0,NULL,NULL,&si,&pi)){
   MessageBoxW(NULL,L"Extract the complete ZIP first.",L"Meridian",MB_ICONERROR);return 1;
 }
 CloseHandle(pi.hThread);CloseHandle(pi.hProcess);return 0;
}
