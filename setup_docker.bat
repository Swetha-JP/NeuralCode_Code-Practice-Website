@echo off
echo Setting up Docker images for NeuralCode...
echo.

set DOCKER_PATH="C:\Program Files\Docker\Docker\resources\bin\docker.exe"

echo Pulling Python image...
%DOCKER_PATH% pull python:3.9-slim

echo Pulling Node.js image...
%DOCKER_PATH% pull node:16-slim

echo Pulling Java image...
%DOCKER_PATH% pull openjdk:11-slim

echo Pulling GCC image...
%DOCKER_PATH% pull gcc:latest

echo Pulling Go image...
%DOCKER_PATH% pull golang:alpine

echo.
echo Docker setup complete!
echo You can now run code in all supported languages.
pause