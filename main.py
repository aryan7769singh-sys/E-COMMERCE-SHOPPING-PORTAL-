import sys
import app

def main():
    print("Launching ShopEasy GUI...")
    try:
        gui_app = app.ShopEasyApp()
        gui_app.mainloop()
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Failed to launch GUI: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
