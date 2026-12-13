# TP 3 — Student Team Report: TDD Relay & CampusPay

Course: Engineering Tools — Session 3 (CM3)
Institution: EPITA — School of Engineering and Computer Science
Instructor: Ismail Lachheb

## Team Information

- Student A: Vaibhav Dineshbhai Nai (vaibhav.nai, @vaibhavnai) — Cycle 1 Tests (RED) & Cycle 3 Logic (GREEN)
- Student B: Completed solo (N/A) — Cycle 2 Tests (RED) & Cycle 1 Logic (GREEN)
- Student C: Completed solo (N/A) — Cycle 3 Tests (RED) & Cycle 2 Logic (GREEN)
- Team / Group ID: Solo submission (TP 3)
- Team GitHub Repository: https://github.com/naivaibhav27/campuspay

## Part 1: Scaffolding, PyTest Setup & Fixture Architecture

### 1. PyTest Fixture Lifecycle (yield vs return)
Using yield splits a fixture into setup and teardown phases. Code before yield creates a fresh WalletRepository() and passes it to the test function; execution pauses while the test runs; code after yield runs automatically during teardown to call repo.clear(). A plain return cannot run cleanup code after the test finishes.

### 2. State Isolation & Flaky Tests
State isolation ensures each test starts from a clean, predictable state so test order does not affect results. If empty_repo used scope="session" and tests mutated the same repository dictionary without cleanup, accounts and modified balances from earlier tests would leak into later tests and cause flaky failures.

## Part 2: TDD Cycle 1 — Models, Validation & Parametrization

Tests Lead (RED): Student A (Vaibhav Dineshbhai Nai — solo)
Logic Implementer (GREEN): Student B (Vaibhav Dineshbhai Nai — solo)

### 1. Inventory of Tests Designed for Cycle 1
- test_wallet_creation_valid: Wallet — Valid attributes initialization
- test_wallet_creation_negative_balance_raises: Wallet — NegativeBalanceError on negative balance
- test_calculate_discount_valid: calculate_discount — Parametrized discount calculations
- test_calculate_discount_invalid_profile_raises: calculate_discount — InvalidProfileError on unrecognized profile

### 2. Parametrized Discount Matrix

@pytest.mark.parametrize(
    "amount_cents,profile,expected_discount",
    [
        (1000, "boursier", 200),
        (1555, "boursier", 311),
        (1000, "standard", 0),
        (0, "boursier", 0),
        (0, "standard", 0),
    ],
)
def test_calculate_discount_valid(amount_cents, profile, expected_discount):
    assert calculate_discount(amount_cents, profile) == expected_discount

### 3. Git TDD Evidence
- Commit SHA for Failing Tests (RED): See git log after test(cycle1): add tests for wallet validation and parametrized discounts
- Commit SHA for Passing Logic (GREEN): See git log after feat(cycle1): implement wallet validation and discount calculation

## Part 3: TDD Cycle 2 — In-Memory Store & Atomic Transfers

Tests Lead (RED): Student B (Vaibhav Dineshbhai Nai — solo)
Logic Implementer (GREEN): Student C (Vaibhav Dineshbhai Nai — solo)

### 1. Inventory of Tests Designed for Cycle 2
- test_add_and_get_wallet: Storage & Retrieval — Store and retrieve wallet by ID
- test_add_duplicate_wallet_raises: Deduplication — DuplicateAccountError on existing ID
- test_transfer_success: Transfer logic — Funds moved accurately between accounts
- test_transfer_insufficient_funds_leaves_balances_untouched: Atomicity guarantee — State unchanged on transfer failure

### 2. Atomic Transfer Verification

def test_transfer_insufficient_funds_leaves_balances_untouched(funded_repo):
    with pytest.raises(InsufficientFundsError):
        funded_repo.transfer("bob.epita", "alice.epita", 9999)
    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000
    assert funded_repo.get_wallet("alice.epita").balance_cents == 5000

### 3. Git TDD Evidence
- Commit SHA for Failing Tests (RED): See git log after test(cycle2): add repo fixtures and atomic transfer tests
- Commit SHA for Passing Logic (GREEN): See git log after feat(cycle2): implement WalletRepository in-memory store and transfer

## Part 4: TDD Cycle 3 — External Isolation & Mocking with monkeypatch

Tests Lead (RED): Student C (Vaibhav Dineshbhai Nai — solo)
Logic Implementer (GREEN): Student A (Vaibhav Dineshbhai Nai — solo)

### 1. Inventory of Tests Designed for Cycle 3
- test_notification_missing_api_key_raises: monkeypatch.delenv — Missing CAMPUSPAY_API_KEY
- test_notification_success_mocked: monkeypatch.setattr — Fake HTTP 200 without network
- test_notification_network_failure_handled: monkeypatch.setattr — requests.exceptions.ConnectionError
- test_pay_with_discount_success: Mocked post + funded repo — End-to-end payment with discount

### 2. Network Isolation Proof
monkeypatch.setattr(requests, "post", fake_post) replaces the requests.post attribute in memory with a local test function (fake_post or a lambda returning DummyResponse) for the duration of the test and restores it afterward. Because requests.post never runs its real network logic, zero real HTTP requests or network packets are transmitted.

### 3. Git TDD Evidence
- Commit SHA for Failing Tests (RED): See git log after test(cycle3): add mocked notification and payment integration tests
- Commit SHA for Passing Logic (GREEN): See git log after feat(cycle3): implement resilient PaymentService

## Part 5: Quality Gate & Coverage Report

Name                          Stmts   Miss Branch BrPart  Cover   Missing
src/campuspay/__init__.py         5      0      0      0   100%
src/campuspay/exceptions.py      16      0      0      0   100%
src/campuspay/repository.py      29      0     10      0   100%
src/campuspay/service.py         30      0      6      0   100%
src/campuspay/wallet.py          21      0     10      0   100%
TOTAL                           101      0     26      0   100%

Final Branch Coverage Percentage: 100 %
