#!/bin/bash

ps -ef | grep twitonomy | grep -v grep | awk '{print $2}' | xargs kill -9
