"""One executable, two entry points."""
import sys
import server
import setup_api

if __name__ == "__main__":
    if "--attach" in sys.argv:
        setup_api.attach()
    elif "--setup" in sys.argv:
        setup_api.main()
    elif "--demo" in sys.argv:
        import demo
        import i18n
        i18n.select("es" if "es" in sys.argv else "pt-BR" if "pt-BR" in sys.argv else "en")
        demo.main()
    else:
        server.main()
