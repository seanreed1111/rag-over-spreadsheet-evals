"""The answer-contract scenarios (architecture §16), one per lesson 3 exposure case in CSV."""

from pytest_bdd import scenarios

from sheet_rag.harness.tests.bdd.steps.answer_contract import answer_contract_steps

answer_contract_steps()
scenarios("features/answer_contract.feature")
