from pythonosc.udp_client import SimpleUDPClient

class OscService:
    def send(self, host: str, port: int, address: str, value: int | float) -> None:
        client = SimpleUDPClient(host, port)
        client.send_message(address, value)

    def trigger(self, host: str, port: int, address: str) -> None:
        self.send(host, port, address, 1)
