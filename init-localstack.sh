#!/bin/bash

awslocal s3 mb s3://datalake-bronze
awslocal s3 mb s3://datalake-silver
awslocal s3 mb s3://datalake-gold
awslocal sqs create-queue --queue-name dlq-validacao
awslocal sns create-topic --name pipeline-status

echo "recursos criados!"