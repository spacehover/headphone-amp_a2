# A2 Rev C · 디지키 코리아 구매 검토

[05P 전체 BOM](./A2_RevC_Full_BOM.html) · [CSV 묶음](./A2_RevC_Full_BOM.zip) · [P1B 보호 보드](../Protection/Protection_BOM.csv) · [방열판 별도 구매](../element14/A2_RevC_Heatsink_BOM.csv)

- 보호 보드 내역과 방열판은 전체 목록에도 포함되어 있으므로 중복 구매하지 않는다. 가격 미확정 품목은 합계에서 제외한다. [앰프 및 외장 부품 원자료](./RevC_DigiKey.csv)는 자동 주문용이 아니다.
- [A등급 업로드](./A2_RevC_A_order.csv)는 15종 34개만 담은 부분 견적이다. [DigiKey myLists 안내](https://www.digikey.kr/ko/help-support/place-an-order/build-a-bom)에 따라 부품번호·수량·고객 참조를 매핑한다. 전체 CSV나 ZIP을 자동 주문용으로 쓰지 않는다. 기존 LCSC 목록과 중복 구매하지 않는다.
- A: 기본 전기 사양과 명목 치수 대조. B: 기구·성능·회로 검토 필요. X: 미선정 또는 규격 불일치. 전체 BOM의 소계는 A와 B의 공개 원화 단가 × 필요 수량이며 X는 합산하지 않는다. 서로 다른 시점의 검색·상품 페이지 표시값으로 실시간 견적이 아니다. 소량 컷테이프 여부, MOQ, 단종, 실재고, 배송·세금과 가격을 주문 직전 확인한다. PCB 제작·조립비와 여분은 별도다.
- 풋프린트·홀 피치·드릴은 KiCad 앰프 보드의 PTH 패드에서 추출했다. 단위 mm. 핀 폭과 공차, 성형, 높이, 인접 부품 및 케이스 간섭 등은 실물 대조가 필요하다. 특히 C2/C6, C5, 보호 보드 R25·R26 및 후면 퓨즈 홀더 치수를 확인한다. 기존 [TI U2](https://www.digikey.kr/ko/products/detail/texas-instruments/LM317T-NOPB/6178)는 품절·재고 표시가 상충해 [ST 후보](https://www.digikey.kr/ko/products/detail/stmicroelectronics/LM317T/591677)로만 비용을 산정했다.

[RC 필터 후보 4종](./RC_candidates.csv)은 B등급으로, 외장 후보 소계에 포함하고 A등급 업로드에서 제외했다. 참고 합계 19,777원(고정부품·배선 별도). RS는 2W 이상이라는 설계 요구에 맞춰 4W 비유도 후보를 선택했다. 시동 허용 펄스와 퓨즈 협조, 어댑터 기동 및 리플, CF1 단자 절연을 실물로 확인해야 한다.

## 결제 전 해결할 항목

1. R4는 6.34kΩ 0.1% 0.25W 이상이 필요하다. 표에 있는 1%는 제외했다. 확인된 [0.1% 정밀형](https://www.digikey.kr/en/products/detail/vishay-sfernice/RCMT0563400BES03/10728804)은 몸체 길이 10.4mm로 홀 간격 10.16mm보다 길다.
2. R7은 2.94Ω 1% 3W 저유도가 원안이다. 3Ω 후보는 일반 권선형이며 승인 대체품이 아니다. 
3. [Q1 데이터시트](https://www.vishay.com/docs/91210/irfp240.pdf)에서 연속 선형 동작 보증이 확인되지 않았다. 무신호 약 18.86V × 0.425A를 실제 케이스 온도에서 견디는지 제조사 확인 및 방열 검증 전 발주 보류. 두 소자 탭을 방열판과 각각 절연한다.
4. 36V 어댑터의 전압 허용차·기동 능력, DC 잭, 패널 홀더와 퓨즈의 DC 차단 정격, 배선·부싱·기구물은 미확정이다. 5×20 AC 전용 퓨즈나 단순 지연 타이머로 대체하지 않는다. 외장 금액은 예시 구성으로 완성품 총액이 아니다.
