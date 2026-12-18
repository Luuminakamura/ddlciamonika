"""One executable, two entry points."""
import sys
import server
import setup_api

if __name__ == "__main__":
    if "--setup" in sys.argv:
        setup_api.main()
    elif "--demo" in sys.argv:
        import demo
        import i18n
        i18n.select("pt-BR" if "pt-BR" in sys.argv else "en")
        demo.main()
    else:
        server.main()
