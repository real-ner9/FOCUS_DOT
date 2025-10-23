import Quartz
import AppKit
import threading
import pygame
import keyboard

pygame.mixer.init()
sound = pygame.mixer.Sound("cs_go-awp-shoot-sound-effect.mp3")


class CrosshairView(AppKit.NSView):
    def drawRect_(self, rect):
        w = self.frame().size.width
        h = self.frame().size.height
        size = 20
        color = AppKit.NSColor.greenColor()
        path = AppKit.NSBezierPath.bezierPath()
        cx, cy = w / 2, h / 2
        path.moveToPoint_((cx - size, cy))
        path.lineToPoint_((cx + size, cy))
        path.moveToPoint_((cx, cy - size))
        path.lineToPoint_((cx, cy + size))
        color.set()
        path.setLineWidth_(2)
        path.stroke()


def make_overlay_for_display(display_id):
    screen = Quartz.CGDisplayBounds(display_id)
    x, y = int(screen.origin.x), int(screen.origin.y)
    w, h = int(screen.size.width), int(screen.size.height)

    window = AppKit.NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
        ((x, y), (w, h)),
        AppKit.NSWindowStyleMaskBorderless,
        AppKit.NSBackingStoreBuffered,
        False
    )

    window.setBackgroundColor_(AppKit.NSColor.clearColor())
    window.setOpaque_(False)
    window.setHasShadow_(False)
    window.setIgnoresMouseEvents_(True)
    window.setLevel_(Quartz.kCGMaximumWindowLevelKey + 1)

    behaviors = (
        AppKit.NSWindowCollectionBehaviorCanJoinAllSpaces |
        AppKit.NSWindowCollectionBehaviorStationary |
        AppKit.NSWindowCollectionBehaviorIgnoresCycle
    )
    window.setCollectionBehavior_(behaviors)
    window.setHidesOnDeactivate_(False)
    window.setCanHide_(False)
    window.setReleasedWhenClosed_(False)

    view = CrosshairView.alloc().initWithFrame_(((0, 0), (w, h)))
    window.setContentView_(view)
    window.orderFrontRegardless()
    return window


def create_overlays():
    app = AppKit.NSApplication.sharedApplication()

    # ✅ Получаем список всех активных дисплеев без CGDirectDisplayID
    display_ids = Quartz.CGGetActiveDisplayList(0, None, None)[1]
    if not display_ids:
        display_ids = [Quartz.CGMainDisplayID()]

    windows = []
    for did in display_ids:
        windows.append(make_overlay_for_display(did))

    AppKit.NSApp.run()


def listen_keys():
    while True:
        key = keyboard.read_event(suppress=False)
        if key.event_type == keyboard.KEY_DOWN:
            if key.name == "enter":
                sound.play()
            elif key.name == "esc":
                AppKit.NSApp.stop_(None)
                break


threading.Thread(target=listen_keys, daemon=True).start()
create_overlays()