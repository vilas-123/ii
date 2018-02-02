#!/bin/bash

ps -ef | grep merged_word2vec_news_overview | grep -v grep | awk '{print $2}' | xargs kill -9
