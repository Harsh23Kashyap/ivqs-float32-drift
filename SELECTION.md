# Paper selection: Xin Li, DigiPen Institute of Technology

Checked 2026-12-02. Quick depth: two candidates shortlisted, and the first one passed the feasibility gate.

## Identity check
The official DigiPen Computer Science faculty page (https://www.digipen.edu/about/our-faculty/computer-science, entry "Xin Li, Ph.D.", title "Professor") says he taught animation, modeling and real-time rendering techniques, and that he published 35 papers, including at SIGGRAPH and in ACM Transactions. The entry lists no specific papers. "Xin Li" is a common name, so I only considered papers whose author block or bibliographic record gives DigiPen Institute of Technology as his affiliation. I found DigiPen-affiliated works through the OpenAlex institution filter (DigiPen Institute of Technology, I216106892, 193 works; DigiPen Institute of Technology Singapore, I4405278082, 79 works) and then checked each paper's own author block.

## Candidate 1: VQS Transformation with an Incremental Approach
- Venue and year: GameOn-Asia 2007 (EUROSIS), session R, paper G1; 4 pages; no DOI found.
- Authors: Xin Li, sole author. The author block reads "Computer Science Department, Digipen Institute of Technology". The topic (key-frame interpolation for animation) matches the teaching areas on his faculty page.
- Open-access text: https://www.eurosis.org/cms/files/conf/gameon-asia/gameon-asia2007/R-SESSION/G1.pdf (sha256 44a6e560f1cb85055f148a167035742422385b11f70aaaba0f04c8551502b223).
- Code and license: no code released. The paper gives the full equations (E.3-1 to E.3-5), a C++ class interface (List 4-1) and pseudocode for its error test (List 5-1). The mechanism can be reimplemented in Python with numpy (installed with pip). There is no LICENSE file to read, because there is no repository.
- Data and license: none needed. The error test draws 200 random VQS key-frame pairs within stated ranges and 200 random vectors. A seeded generator recreates this locally, so no data license applies.
- Feasibility gate:
  - authorship: pass (DigiPen affiliation in the paper's own author block)
  - access: pass (open PDF)
  - artifact: pass as a reimplementation; no released code
  - data: pass (synthetic, generated locally)
  - compute fit: pass. Each method runs 4,000,000 vertex transforms (200 pairs x 100 steps x 200 vectors). As vectorized numpy, I estimate this takes well under 15 minutes per run, rerun included. This is an estimate, not yet run.
  - scale: pass (the paper's own test size fits, so nothing needs to be scaled down)
- Timing: the cost claim is an operation count (28 multiplications and 17 additions per standard VQS transform against 9 and 9 per incremental step). It can be checked by counting operations, so no wall-clock timing study is needed.
- Substance scores:
  - scientific value 12 of 30: a short workshop paper; the incremental rotation by a constant quaternion power is a known idea, and the test is small
  - centrality 22 of 25: sole author, in his teaching area, building on his own 2006 Game Developer article
  - headroom 16 of 20: the drift result is one float32 run at 100 steps, shown only as plots, with no seed, no double-precision run and no longer step counts
  - scale invariance 15 of 15: runs at full scale
  - application and fit 8 of 10: numpy on a CPU-only laptop; the method targets animation code
  - Total: 73 of 100.

## Candidate 2: iSlerp: An Incremental Approach to Slerp
- Venue and year: Journal of Graphics Tools 12(3), pages 1 to 6, 2007; DOI 10.1080/2151237x.2007.10129245.
- Authors: Xin Li, sole author, DigiPen Institute of Technology (OpenAlex record).
- Open-access text: none. OpenAlex reports oa_status "closed" and no repository full text.
- Code and data: none found.
- Feasibility gate: fails on access, so I did not score it.

## Not evaluated
Two more DigiPen-affiliated records turned up and were not evaluated, because candidate 1 passed: "3D Model Compression over ASCII Encoded Using Rotational and Reflective Symmetry" (KST 2018, with Thanyatorn Tayangkanon and Pavadee Sompagdee, IEEE, closed access) and "Real-Time Object-Space Edge Detection using OpenCL" (2013, with Dwight House, per OpenAlex).

## Chosen paper
Chosen paper: VQS Transformation with an Incremental Approach (Xin Li, GameOn-Asia 2007). It is the first shortlisted candidate to pass every gate item. Its primary experiment, the float32 drift test of Section 5 (Figures 5-1 and 5-2), needs only numpy and locally generated data, and it runs at the paper's own scale. Candidate 2 fails on access.
