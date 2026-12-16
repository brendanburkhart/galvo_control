import grpc
import surpass_galvo_control.galvo_pb2 as galvo_pb2
import surpass_galvo_control.galvo_pb2_grpc as galvo_pb2_grpc
import google.protobuf.empty_pb2


class Client:
    def __init__(self, hostname="localhost", port=50051):
        self.channel = grpc.insecure_channel(f"{hostname}:{port}")
        self.stub = galvo_pb2_grpc.GalvoStub(self.channel)

    # Blocking movement
    def move(self, setpoint: tuple[float, float]) -> bool:
        try:
            self.stub.Move(galvo_pb2.GalvoSetpoint(x=setpoint[0], y=setpoint[1]))
            return True
        except grpc.RpcError as e:
            print(f"Failed to move galvo: gRPC error {e.code()}: {e.details()}")
            return False

    def close(self):
        self.channel.close()

