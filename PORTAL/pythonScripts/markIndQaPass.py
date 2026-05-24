import sys
import pymongo
from datetime import datetime, timezone

def main():
    if len(sys.argv) != 7:
        print("Usage: python3.9 makQaPass.py <frmRepId> <toRepId> <sndT> <wlId> <usrNme> <reason>")
        return

    frRpId = int(sys.argv[1])
    sr = int(sys.argv[2])
    sndTyp = sys.argv[3]
    wlIds = int(sys.argv[4])
    usr = sys.argv[5]
    rsn = sys.argv[6]
    tpVal = 0
    im_samples_query = None

    #mongoDb = "mongodb://sasadla:sasadla123*@host.docker.internal:27019/?authSource=admin&authMechanism=DEFAULT"
    mongoDb = "mongodb://sasadla:sasadla123*@host.docker.internal:27019/?authSource=admin&authMechanism=DEFAULT"
    client = pymongo.MongoClient(mongoDb)
    db_hursPortal = client['hursPortal'] # QA_Samples

    QASampleCol = db_hursPortal['QASamples']

    message = ""

    im_samples_query = {
        "wlId": int(wlIds)
        ,"reportId":frRpId
        ,"sr":sr  
        ,"qaReason.0.comment": ""
        ,"qaRemoved" : "N"  

    }

    docs = QASampleCol.find(im_samples_query)

   
    for doc in docs:
        qa_reason = doc.get("qaReason", {})
        max_key = max(map(int, qa_reason.keys()), default=-1)
        next_key = str(max_key + 1)

        # Add new entry
        qa_reason[next_key] = {
            "comment": rsn,
            "commenterType": "QATM",
            "madeBy": usr,
            "madeOn": datetime.now(timezone.utc)
        }

        # Update the document
        QASampleCol.update_one(
            { "_id": doc["_id"] },
            {
            "$set": {
                    "qaReason": qa_reason,
                    "passedQA": sndTyp, # or "F" or "N"
                    "wooFields.updatedOn": datetime.now(timezone.utc),
                    "wooFields.updatedBy": usr
                }
            }
        )

    stt = ""
    if sndTyp == "Y":
        stt = "Passed"
    elif sndTyp == "F":
        stt = "Failed"
    elif sndTyp == "N":
        stt = "In QA Queue"
    else:
        stt = "Unknown Status"

    message += '{"Status" : "Marked QA '+stt+' for Report Id: ' + str(frRpId) + ' And sr: ' + str(sr) +'"}'
    print(message)


if __name__ == "__main__":
    main()