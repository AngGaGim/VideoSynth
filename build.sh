#!/bin/bash

# work dir
work_dir=$(cd `dirname $0`; pwd)
# Check if the system is macOS
if [[ "$(uname)" == "Darwin" ]]; then
    # macOS path
    docker_registry_local=/Users/hbc/Documents/docker-registry
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" || "$OSTYPE" == "win32" ]]; then
    # Windows path (for Git Bash or similar environments)
    docker_registry_local="/mnt/d/work/docker"
else
    # Other systems (assuming Linux)
    docker_registry_local=/mnt/d/work/docker
fi
# docker registry a100
docker_registry_a100=/data/develop/hbc/docker/projects
# tag
tag=v0.1.4

# api image
image=rag-base
image_tag=$image:$tag
image_file=$image.$tag.tar


log() {
  local log_type=$1
  local text=$2
  local color_code
  local reset_color="\033[0m"

  case $log_type in
    info)
      color_code="\033[1;37m"  # 亮白色
      ;;
    success)
      color_code="\033[1;32m"  # 亮绿色
      ;;
    warning)
      color_code="\033[1;33m"  # 亮黄色
      ;;
    error)
      color_code="\033[1;31m"  # 亮红色
      ;;
    *)
      color_code="\033[0m"     # 默认颜色
      ;;
  esac

  printf "%b%s %s%b\n" "$color_code" "$(date +'%Y-%m-%d %H:%M:%S')" "$text" "$reset_color"
}

log warning "项目工作目录：$work_dir"
log warning "docker镜像仓库：$docker_registry_local"
log warning "服务器a100 docker镜像仓库：$docker_registry_a100"
log warning "tag: $tag"

build_api() {
  cd $work_dir
  start_time=$(date +%s)
  log info "进入api目录，开始构建api，当前时间：$(date)"
  docker build --platform linux/amd64 -t $image_tag .
  docker save -o $docker_registry_local/$image_file $image_tag
  gzip $docker_registry_local/$image_file
  end_time=$(date +%s)
  log success "api构建完成，耗时：$((end_time-start_time))s"
}


push_to_server() {
  start_time=$(date +%s)
  log info "开始推送镜像到服务器，当前时间：$(date)"
  scp -P 36666 $docker_registry_local/$image_file.gz huangbaichao@10.8.0.5:$docker_registry_a100
  end_time=$(date +%s)
  log success "推送镜像到服务器完成，耗时：$((end_time-start_time))s"
}

build_api
sleep 1
#push_to_server
