FROM ubuntu:20.04

RUN export DEBIAN_FRONTEND=noninteractive \
  && apt update \
  && apt install -y \
  build-essential \
  cmake \
  curl \
  libasound2-dev \
  python3 \
  python3-dev \
  python3-pip \
  && pip3 install librosa

RUN mkdir -p /miro_audio_node

RUN export DEBIAN_FRONTEND=noninteractive \
  && echo "deb http://packages.ros.org/ros/ubuntu focal main" > /etc/apt/sources.list.d/ros-latest.list \
  && curl -s https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc | apt-key add - \
  && apt update \
  && apt install -y \
  python3-rosdep \
  python3-rosinstall \
  python3-rosinstall-generator \
  python3-wstool \
  ros-noetic-ros-base \
  ros-noetic-audio-common \
  && rosdep init

RUN apt clean \
  && rm -rf /var/lib/apt/lists/*

COPY docker-entrypoint.sh /miro_audio_node/docker-entrypoint.sh
COPY src /miro_audio_node/src

WORKDIR /miro_audio_node
RUN . /opt/ros/noetic/setup.sh \
  && catkin_make

ENTRYPOINT [ "/miro_audio_node/docker-entrypoint.sh" ]
