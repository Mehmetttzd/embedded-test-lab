from src.host_client import HostClient


def main():
    with HostClient() as dev:
        print("[host] Connected")
        print("[host] ping ->", dev.ping())
        print("[host] set_mode SAFE ->", dev.set_mode("SAFE"))
        print("[host] read_temp ->", dev.read_temp())
        print("[host] stop_device ->", dev.stop_device())


if __name__ == "__main__":
    main()
