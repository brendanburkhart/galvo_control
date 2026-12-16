# Galvo control server

Allows multi-proces/multi-computer control of 2-axis galvo beam steering via gRPC. 

### Usage

Setup a virtual environment, e.g. on Windows:
```sh
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Generate `gRPC` stubs:
```sh
python -m grpc_tools.protoc -I protos --python_out=src --pyi_out=src --grpc_python_out=src protos/surpass_galvo_control/galvo.proto
```

Run server on computer with galvo:
```sh
python ./src/server.py --device Dev5
```

Run client demo on same or different computer:
```sh
python ./src/example.py --host 169.254.208.1
```
