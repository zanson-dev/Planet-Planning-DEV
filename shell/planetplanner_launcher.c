#include <windows.h>
#include <stdio.h>

// Minimal launcher: runs shell/scripts/start.sh via WSL.
int WINAPI WinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance, LPSTR lpCmdLine, int nCmdShow) {
    char exePath[MAX_PATH];
    char dirPath[MAX_PATH];
    DWORD len = GetModuleFileNameA(NULL, exePath, MAX_PATH);
    if (len == 0 || len == MAX_PATH) {
        MessageBoxA(NULL, "Failed to resolve launcher path.", "Planet Planner", MB_ICONERROR | MB_OK);
        return 1;
    }

    // Strip filename to get directory.
    snprintf(dirPath, sizeof(dirPath), "%s", exePath);
    for (int i = (int)strlen(dirPath) - 1; i >= 0; --i) {
        if (dirPath[i] == '\\' || dirPath[i] == '/') {
            dirPath[i + 1] = '\0';
            break;
        }
    }

    // Build WSL command. Use wslpath to convert to Linux path.
    char cmd[4096];
    snprintf(cmd, sizeof(cmd),
        "wsl.exe -e bash -lc \"chmod +x $(wslpath -a '%sscripts\\\\start.sh') && $(wslpath -a '%sscripts\\\\start.sh')\"",
        dirPath, dirPath);

    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    ZeroMemory(&si, sizeof(si));
    si.cb = sizeof(si);
    ZeroMemory(&pi, sizeof(pi));

    if (!CreateProcessA(NULL, cmd, NULL, NULL, FALSE, 0, NULL, NULL, &si, &pi)) {
        MessageBoxA(NULL, "Failed to start via WSL. Is WSL installed?", "Planet Planner", MB_ICONERROR | MB_OK);
        return 1;
    }

    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    return 0;
}
