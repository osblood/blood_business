#!/bin/sh
# Pictures of every page, for a person to look at: shots.sh PROGRAM FOLDER
here=$(cd "$(dirname "$0")" && pwd)
L() { python3 "$here/look.py" "$P" "$F" "$@"; }
P=$1 F=$2
L click:"Acme Robotics" shot:rec_over click:Links shot:rec_links click:Details shot:rec_details click:Edit shot:rec_edit &
L click:Sales shot:board click:Deals shot:deals click:Calendar shot:month click:Money shot:money click:INV-2026-0012 shot:invoice &
L click:Accounting shot:rep_pl click:"By month" shot:rep_month click:"Balance sheet" shot:rep_bs click:"Open items" shot:rep_open click:Ledger shot:rep_ledger click:"Cash flow" shot:rep_cash &
L click:Capital shot:cap click:Team shot:team click:Support shot:support click:"Notes and files" shot:notes click:People shot:people click:"Aicha" shot:person &
L click:Map shot:map click:Work shot:work click:"Every command" shot:commands click:Settings shot:settings click:"Whoami" shot:whoami &
L click:Search type:"meridian" shot:palette &
wait
