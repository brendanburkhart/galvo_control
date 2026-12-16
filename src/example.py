import argparse
import logging
import time

import grpc
import surpass_galvo_control.galvo_pb2 as galvo_pb2
import surpass_galvo_control.galvo_pb2_grpc as galvo_pb2_grpc
import google.protobuf.empty_pb2

def run(hostname: str):
    # Use 'with' to ensure the gRPC channel closes cleanly on exit
    with grpc.insecure_channel(f"{hostname}:50051") as channel:
        client = galvo_pb2_grpc.GalvoStub(channel)

        try:
            client.Move(galvo_pb2.GalvoSetpoint(x=1.0, y=-0.5))
            print("Moved to (1.0, -0.5)")
            sp = client.Read(google.protobuf.empty_pb2.Empty())
            print(f"Current setpoint: ({sp.x}, {sp.y})")
            time.sleep(2.0)

            client.Move(galvo_pb2.GalvoSetpoint(x=-1.0, y=-0.5))
            print("Moved to (-1.0, -0.5)")
            sp = client.Read(google.protobuf.empty_pb2.Empty())
            print(f"Current setpoint: ({sp.x}, {sp.y})")
            time.sleep(2.0)

            # Return to origin (0.0V, 0.0V)
            client.Move(galvo_pb2.GalvoSetpoint(x=0.0, y=0.0))
            print("Returned to (0.0, 0.0)")
            sp = client.Read(google.protobuf.empty_pb2.Empty())
            print(f"Current setpoint: ({sp.x}, {sp.y})")
            time.sleep(2.0)

        except grpc.RpcError as e:
            print(f"gRPC error [{e.code()}]: {e.details()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Galvo Control Demo")
    parser.add_argument(
        "--host", type=str, default="localhost", help="Server host (default: localhost)"
    )
    args = parser.parse_args()

    run(args.host)

