from curriculum.schema import domain, module, t

DOMAIN = domain(
    "interview_prep", "Interview Preparation",
    summary="A repeatable method for solving unseen problems and presenting the solution in a coding interview.",
    icon="mdi6.account-tie-voice-outline", color="#64748B",
    modules=[
        module("problem_solving", "Problem-Solving Method", "industry", [
            t("solving_framework", "A Framework for Solving Problems",
              "Clarify, work through examples, start with brute force, optimise, code, then test."),
            t("pattern_recognition", "Recognising Problem Patterns",
              "Mapping clues in a problem statement to techniques such as two pointers, BFS, heaps or DP."),
            t("edge_cases", "Testing and Edge Cases",
              "Empty inputs, duplicates, extremes and very large inputs, and testing a solution by hand."),
        ], summary="How to approach a problem you have never seen."),
        module("coding_interviews", "Coding Interviews", "industry", [
            t("communication", "Thinking Aloud", "Explaining your approach, trade-offs and complexity while you code."),
            t("mock_interviews", "Mock Interviews",
              "Timed practice under interview conditions, and reviewing your performance afterwards."),
        ], summary="Turning a correct solution into a strong interview."),
    ],
)
