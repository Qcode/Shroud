#!/bin/bash

# Same device cases

source .venv/bin/activate

for dir in ali-plt ali-shiba shiba-ali shiba-plt; do
	subdirs=(data/$dir/*)
	dir1="$(basename "${subdirs[0]%/}")"
	dir2="$(basename "${subdirs[1]%/}")"
	python3 feature_extractor.py $dir/$dir1 $dir/$dir2
        python3 traffic_classifier.py $dir/$dir1 $dir/$dir2
done

for dir in ali-plt-shiba ali-plt-shiba-confound; do
	subdirs=(data/$dir/*)
	dir1="$(basename "${subdirs[0]%/}")"
	dir2="$(basename "${subdirs[1]%/}")"
	python3 feature_extractor.py --hci $dir/$dir1 $dir/$dir2
	python3 traffic_classifier.py $dir/$dir1 $dir/$dir2
done

# For Shiba, cut off the last second of traffic. The slight timing difference between disconnection
# of phone vs headphone led to distinguishable results, but this is a data collection artifact

for dir in shiba-plt-ali shiba-plt-ali-confound; do
	subdirs=(data/$dir/*)
	dir1="$(basename "${subdirs[0]%/}")"
	dir2="$(basename "${subdirs[1]%/}")"
	python3 feature_extractor.py --hci --end 59 $dir/$dir1 $dir/$dir2
	python3 traffic_classifier.py --end 59 $dir/$dir1 $dir/$dir2
done
