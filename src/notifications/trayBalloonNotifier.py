import threading
import time

import win32api
import win32con
import win32gui

_WM_TRAYICON = win32con.WM_USER + 20


class TrayBalloonNotifier:
    """Shows Windows tray balloon notifications.

    Unlike plyer's Windows backend, this explicitly removes the tray icon
    after each notification instead of relying on __del__/atexit, which
    otherwise leaves ghost icons accumulating in the taskbar."""

    def publish(self, event) -> None:
        threading.Thread(target=self._show, args=(event,), daemon=True).start()

    def _show(self, event) -> None:
        try:
            self._showBalloon(event)
        except Exception:
            pass

    def _showBalloon(self, event) -> None:
        hinst = win32api.GetModuleHandle(None)
        className = f"CheckGDITrayIcon{id(event)}"
        messageMap = {win32con.WM_DESTROY: lambda hwnd, msg, wparam, lparam: 0}
        wndClass = win32gui.WNDCLASS()
        wndClass.hInstance = hinst
        wndClass.lpszClassName = className
        wndClass.lpfnWndProc = messageMap
        classAtom = win32gui.RegisterClass(wndClass)
        hwnd = win32gui.CreateWindow(
            classAtom, className, win32con.WS_OVERLAPPED, 0, 0, 0, 0, 0, 0, hinst, None
        )
        win32gui.UpdateWindow(hwnd)

        hicon = self._loadIcon(event.app_icon)
        timeout = max(event.timeout, 1)
        try:
            flags = win32gui.NIF_ICON | win32gui.NIF_MESSAGE | win32gui.NIF_TIP
            win32gui.Shell_NotifyIcon(
                win32gui.NIM_ADD, (hwnd, 0, flags, _WM_TRAYICON, hicon, event.app_name)
            )
            win32gui.Shell_NotifyIcon(
                win32gui.NIM_MODIFY,
                (hwnd, 0, win32gui.NIF_INFO, _WM_TRAYICON, hicon, event.app_name,
                 event.message, timeout * 1000, event.title),
            )
            time.sleep(timeout)
        finally:
            win32gui.Shell_NotifyIcon(win32gui.NIM_DELETE, (hwnd, 0))
            win32gui.DestroyWindow(hwnd)
            win32gui.UnregisterClass(classAtom, hinst)
            if hicon:
                win32gui.DestroyIcon(hicon)

    @staticmethod
    def _loadIcon(app_icon: str):
        if app_icon:
            try:
                return win32gui.LoadImage(
                    0, app_icon, win32con.IMAGE_ICON, 0, 0,
                    win32con.LR_LOADFROMFILE | win32con.LR_DEFAULTSIZE,
                )
            except Exception:
                pass
        return win32gui.LoadIcon(0, win32con.IDI_APPLICATION)
