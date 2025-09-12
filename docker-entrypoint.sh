#!/bin/bash
SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
source ${SCRIPT_DIR}/devel/setup.bash
roslaunch --wait miro_audio_node miro_audio_node.launch
