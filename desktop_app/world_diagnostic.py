import ctypes
import time


def main():
    ctypes.windll.user32.SetProcessDpiAwarenessContext(
        ctypes.c_void_p(-4)
    )

    from desktop_app.world.model import DesktopWorld

    world = DesktopWorld()

    try:
        while True:
            snapshot = world.refresh(force=True)

            print("\n" + "=" * 70)

            print("MONITORS:", len(snapshot.monitors))

            for monitor in snapshot.monitors:
                print(
                    monitor.identifier,
                    monitor.bounds,
                    "PRIMARY:", monitor.primary
                )

            print("WINDOWS:", len(snapshot.windows))
            print("SURFACES:", len(snapshot.surfaces))
            print("CURSOR:", snapshot.cursor)

            for surface in snapshot.surfaces:
                print(
                    surface.kind,
                    surface.identifier,
                    (surface.x1, surface.y1),
                    (surface.x2, surface.y2)
                )

            time.sleep(3)

    except KeyboardInterrupt:
        print("\nDesktop diagnostic stopped")


if __name__ == "__main__":
    main()
