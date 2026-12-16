python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m grpc_tools.protoc -I protos --python_out=src --pyi_out=src --grpc_python_out=src protos\galvo_control\galvo.proto
