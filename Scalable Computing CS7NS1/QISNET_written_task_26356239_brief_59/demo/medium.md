A. Framing
I chose NET-02, metro-scale entanglement distribution between two nodes. The claim is that metro-scale entanglement distribution is operational today. I would tag this `demonstrated` because links of this kind have been built and reported, so the physics is not really in question.

B. Construct
The construct I use is the link budget and the fidelity decay from the module, covered in the networking and noise lectures (W07/L1, W03/L1). A link produces pairs at a rate set by the attempt rate and the success probability, so a link with a higher attempt rate or a better detector produces more pairs per second. Each pair's fidelity decays with time according to the T2 constant of the memory. A two-hop chain therefore needs both links to hold a pair at the same time, and the end-to-end fidelity is the product of the two link fidelities and the swap terms. This is the standard model we implemented in Project 2, and it is the model the module uses for the reference scenarios.

C. Numbers
My Project 2 artefact records a minimum acceptable rate of 203.3 pairs per second for my variant, so the link is capable of supporting metro operation. The reference policy in my artefact reaches a rate of 257.8 pairs per second, which is above that minimum, and its mean fidelity is 0.7135, above the 0.6921 requirement. The p95 latency is 37.4651 ms, which is comfortably inside the 57.2 ms budget. On that basis the same physics should hold over a metro span, provided the loss is not too much worse than in my variant. My variant's f_link is 0.8823, so there is some margin before the fidelity requirement bites.

D. Boundary
The claim breaks down because loss increases with distance. Metro fibre is longer than the links in my simulation, so p_success will be lower, and a lower p_success means fewer pairs and more waiting. Waiting is the problem because the memory decays while the chain waits for the second pair. There are also practical issues such as synchronisation between the two nodes, detector timing and the fact that a demonstration is not the same thing as a working service that an application can call. In the module's terms, the link layer works but the layers above it are not demonstrated.

E. Contribution
I think the limiting factor for metro operation will be the memory rather than the fibre, because fibre loss can be improved with better equipment and better detectors, whereas the memory lifetime is set by the hardware and the materials. If the waiting time becomes comparable to T2 then the fidelity will fall below the requirement and the link will stop being useful even though the rate is still acceptable. This would be falsified if metro links with long waiting times still met their fidelity targets in practice.

F. Ledger
W07/L1, W03/L1, W05/L1, P2:T4. The other three items, ranked by how soon the module could test them: ART-03 first, because teleportation is a three-qubit circuit that I can simulate directly and the misconception is easy to expose; COM-07 second, because error correction is covered in the lectures and the thresholds can be discussed; SEN-05 last, because squeezing is not something the module simulates and would need hardware.
