import argparse
from concurrent import futures
import logging

import nidaqmx
import grpc
import surpass_galvo_control.galvo_pb2 as galvo_pb2
import surpass_galvo_control.galvo_pb2_grpc as galvo_pb2_grpc
import google.protobuf.empty_pb2

class GalvoControl(galvo_pb2_grpc.GalvoServicer):
    def __init__(self, device_name: str):
        # Initialize the DAQmx task for controlling the galvo mirrors
        self.mirror_rx = nidaqmx.Task()
        self.setpoint = [ 0.0, 0.0 ]
        try:
            self.mirror_rx.ao_channels.add_ao_voltage_chan(f"{device_name}/ao0", min_val=-10.0, max_val=10.0)  # X-axis
            self.mirror_rx.ao_channels.add_ao_voltage_chan(f"{device_name}/ao1", min_val=-10.0, max_val=10.0)  # Y-axis
            self.mirror_rx.write([ 0.0, 0.0 ])
        except Exception as e:
            logging.error("Failed to initialize DAQ task: %s", e)
            self.mirror_rx.close()
            raise

    def Move(self, request: galvo_pb2.GalvoSetpoint, context) -> google.protobuf.empty_pb2.Empty:
        try:
            self.mirror_rx.write([request.x, request.y])
            self.setpoint = [request.x, request.y]
        except nidaqmx.DaqError as e:
            logging.error("DAQ write failed: %s", e)
            context.abort(grpc.StatusCode.OUT_OF_RANGE, str(e))
        return google.protobuf.empty_pb2.Empty()

    def Read(self, request: google.protobuf.empty_pb2.Empty, context) -> galvo_pb2.GalvoSetpoint:
        return galvo_pb2.GalvoSetpoint(x=self.setpoint[0], y=self.setpoint[1])

    def close(self):
        """Call this during server shutdown"""
        try:
            self.mirror_rx.write([0.0, 0.0])
            self.mirror_rx.close()
        except nidaqmx.DaqError as e:
            print(f"Error closing DAQ task: {e}")

def serve(device_name: str):
    port = "50051"
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=1))
    controller = GalvoControl(device_name)
    galvo_pb2_grpc.add_GalvoServicer_to_server(controller, server)
    server.add_insecure_port("[::]:" + port)
    server.start()
    print("Galvo control server started, listening on " + port)
    try:
        server.wait_for_termination()
    finally:
        controller.close()


if __name__ == "__main__":
    logging.basicConfig()

    argparse = argparse.ArgumentParser(description="Galvo Control Server")
    argparse.add_argument("--device", type=str, default="Dev5", help="DAQ device name (default: Dev5)")
    args = argparse.parse_args()

    serve(args.device)
