#!/bin/bash

ps -ef | grep merged_word2vec_swot | grep -v grep | awk '{print $2}' | xargs kill -9
