
import logging
import time

import grpc
import galvo_control.galvo_pb2 as galvo_pb2
import galvo_control.galvo_pb2_grpc as galvo_pb2_grpc


def run():
    # Use 'with' to ensure the gRPC channel closes cleanly on exit
    with grpc.insecure_channel("localhost:50051") as channel:
        stub = galvo_pb2_grpc.GalvoStub(channel)

        try:
            stub.Move(galvo_pb2.GalvoSetpoint(x=1.0, y=-0.5))
            print("Moved to (1.0, -0.5)")
            time.sleep(2.0)

            stub.Move(galvo_pb2.GalvoSetpoint(x=-1.0, y=-0.5))
            print("Moved to (-1.0, -0.5)")
            time.sleep(2.0)

            # Return to origin (0.0V, 0.0V)
            stub.Move(galvo_pb2.GalvoSetpoint(x=0.0, y=0.0))
            print("Returned to (0.0, 0.0)")

        except grpc.RpcError as e:
            print(f"gRPC error [{e.code()}]: {e.details()}")


if __name__ == "__main__":
    run()
