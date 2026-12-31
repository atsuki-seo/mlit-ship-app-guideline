---- MODULE Proximity ----
EXTENDS Integers

CONSTANTS
    MaxTime,
    SendEvery,
    StaleAfter,
    WarnDist,
    PlaintextRelay,
    StopSend,
    TrustStale,
    AdminSeesPos,
    SkipCellCleanup

VARIABLES
    t,
    dist,
    cellA,
    keyA,
    lastSendA,
    lastSendB,
    lastHeard,
    warning,
    trusted,
    relayCellA,
    relayKeyA,
    leftoverA,
    relayHasPlain,
    adminHasPos,
    adminCellA,
    adminUpdatedA,
    sentA,
    sentB,
    bOutage,
    crossed,
    rotated

vars == <<t, dist, cellA, keyA, lastSendA, lastSendB, lastHeard, warning, trusted,
         relayCellA, relayKeyA, leftoverA, relayHasPlain, adminHasPos, adminCellA,
         adminUpdatedA, sentA, sentB, bOutage, crossed, rotated>>

Init ==
    /\ t = 0
    /\ dist = 800
    /\ cellA = 0
    /\ keyA = 0
    /\ lastSendA = -SendEvery
    /\ lastSendB = -SendEvery
    /\ lastHeard = -StaleAfter
    /\ warning = FALSE
    /\ trusted = TRUE
    /\ relayCellA = -1
    /\ relayKeyA = -1
    /\ leftoverA = FALSE
    /\ relayHasPlain = FALSE
    /\ adminHasPos = FALSE
    /\ adminCellA = -1
    /\ adminUpdatedA = -1
    /\ sentA = FALSE
    /\ sentB = FALSE
    /\ bOutage = FALSE
    /\ crossed = FALSE
    /\ rotated = FALSE

SendA ==
    /\ ~StopSend
    /\ t - lastSendA >= SendEvery
    /\ lastSendA' = t
    /\ sentA' = TRUE
    /\ relayCellA' = cellA
    /\ relayKeyA' = IF t >= 3 THEN 1 ELSE keyA
    /\ leftoverA' = IF SkipCellCleanup /\ crossed THEN TRUE ELSE FALSE
    /\ adminCellA' = cellA
    /\ adminUpdatedA' = t
    /\ relayHasPlain' = PlaintextRelay
    /\ adminHasPos' = (AdminSeesPos \/ PlaintextRelay)

HoldA ==
    /\ \/ StopSend
       \/ t - lastSendA < SendEvery
    /\ UNCHANGED <<lastSendA, sentA, relayCellA, relayKeyA, leftoverA,
                   adminCellA, adminUpdatedA, relayHasPlain, adminHasPos>>

SendB ==
    /\ ~bOutage
    /\ t - lastSendB >= SendEvery
    /\ lastSendB' = t
    /\ sentB' = TRUE
    /\ lastHeard' = t

HoldB ==
    /\ \/ bOutage
       \/ t - lastSendB < SendEvery
    /\ UNCHANGED <<lastSendB, sentB, lastHeard>>

Step ==
    /\ t < MaxTime
    /\ t' = t + 1
    /\ dist' = IF dist > 400 THEN dist - 100 ELSE dist
    /\ cellA' = IF t >= 4 THEN 1 ELSE cellA
    /\ crossed' = (crossed \/ (t >= 4))
    /\ keyA' = IF t >= 3 THEN 1 ELSE keyA
    /\ rotated' = (rotated \/ (t >= 3))
    /\ bOutage' = (bOutage \/ (t >= 4))
    /\ (SendA \/ HoldA)
    /\ (SendB \/ HoldB)
    /\ trusted' = IF TrustStale THEN TRUE
                  ELSE (lastHeard' < 0 \/ t + 1 - lastHeard' < StaleAfter)
    /\ warning' = (dist' <= WarnDist /\ trusted')

Done ==
    /\ t = MaxTime
    /\ UNCHANGED vars

Next == Step \/ Done

Spec == Init /\ [][Next]_vars

NoPlaintext == ~relayHasPlain
AdminBlind == ~adminHasPos
AdminSeesOnlyCoarse ==
    /\ adminCellA = relayCellA
    /\ adminUpdatedA = IF lastSendA < 0 THEN -1 ELSE lastSendA
MustSend == sentA \/ t < SendEvery
StaleMeansUntrusted == lastHeard < 0 \/ ~trusted \/ (t - lastHeard < StaleAfter)
WarnWhenClose == (dist <= WarnDist /\ trusted) => warning \/ t = 0
CellClean == ~crossed \/ lastSendA < 6 \/ (relayCellA = 1 /\ ~leftoverA)
KeyAligned == ~rotated \/ lastSendA < 3 \/ relayKeyA = 1

====
