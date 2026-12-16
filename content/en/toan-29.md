---
id: toan-29
lang: en
khoa: toan-e
cap: 2
thu_tu: 29
tieu_de: "Do 23 people often share a birthday?"
mo_ta: "Simulate with one die, then work out the chance of a shared birthday using the complement."
tuoi: "16-18"
phut: 25
muc_tieu: ["Simulate 20 rounds with a die and compare with 1 − 360/1296 ≈ 72%; correctly work out the chance that at least 2 of 23 people share a birthday (≈ 50.7%) using the complement"]
o_truong_goi_la: "biến cố đối (complementary event), định nghĩa cổ điển của xác suất (classical probability), chỉnh hợp (arrangements) — Vietnamese Math 10, Kết nối tri thức, lessons 24, 26; Math 11, lesson 30"
nhay_cam: false
chua_day_thu: true
trang_thai: da_dang
ban_goc: "toan-29 v1 (Vietnamese)"
kiem_ngay: 2026-12-16
---

# Do 23 people often share a birthday?
25 minutes · ages 16–18 · **not yet tested**

**Your child can:** simulate 20 rounds with a die and compare with theory (about 72%), then correctly work out the chance that at least 2 of 23 people share a birthday (about 50.7%) using the complement.

**At school this is called:** *biến cố đối* (complementary event), *định nghĩa cổ điển của xác suất* (classical probability), *chỉnh hợp* (arrangements). Grade 10 Kết nối tri thức, lessons 24, 26; Grade 11, lesson 30.

**You need:** 1 die, paper, a pen, a calculator.

**Assumptions:** 365 days a year, every birthday equally likely, 29 February ignored [our simplifying assumption].

**Recall (2 min).**

- Last lesson: "What does V'(x) = 0 mean for the box?"
- toan-23: "Why are (3, 4) and (4, 3) two different outcomes?"

**Ask (3 min).** "In a class of 23, what is the chance at least 2 share a birthday: under 10%, about 25%, or about 50%?" Your child guesses.

**Do (15 min)**

1. Small model: a "year" of 6 days, each "person" one roll. Roll 4 times; any repeat? Do 20 rounds and record the share with a repeat.
2. Your child uses the complement: no repeat = 6 × 5 × 4 × 3 / 6⁴ = 360/1296. Some repeat ≈ 1 − 0.28 = 0.72. Compare with step 1.
3. Do the same for 365 days and 23 people: P(no match) = (365 × 364 × … × 343) / 365²³. Multiply step by step on the calculator.
4. Result: P(some match) ≈ 0.507. Count the pairs: 23 × 22 ÷ 2 = 253.


**Talk (4 min)**

- "Why is 'nobody matches' easier to work out?"
  - Model answer: "There's only one way: each new person avoids all the earlier days. 'Some match' can happen in a huge number of ways."
  - If your child says "we could count it directly": "With 23 people, what cases does 'some match' include? Try listing them."
- "So in a class of 23 there's a 50% chance someone shares YOUR birthday?"
  - Model answer: "No, that's a different question: 1 − (364/365)²² ≈ 5.9%. The 50% is about any of the 253 pairs."

**Common mix-up:** thinking you need about 183 people (half a year) for 50%. Mixing up "matches someone" with "matches me".

**Check (1 min).** "Roll a die 3 times. What's the chance all 3 numbers differ?" Pass: 6 × 5 × 4 / 216 = 5/9 ≈ 56%.

**10-minute version:** skip the rolling. Do step 2 and the "matches you" question, then the check.

**Next:** a medical example of fooled intuition (toan-30).

---
*Source: written by Peter Tran with help from AI tools. Licence: CC BY-NC-SA 4.0. Status: not yet tested.*
