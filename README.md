# Sippy Hamster 홈페이지

## 먼저 보기
`preview` 폴더의 `index.html` 을 더블클릭하세요. 설치할 것은 없습니다.

## 인터넷에 올리기 (처음 한 번, 무료)
1. github.com 에 가입하고 New repository 를 누릅니다. 이름은 예를 들어 `korean-drinks`, 공개 범위는 Public.
2. `uploading an existing file` 을 누르고, `github-upload` 폴더를 **열어서 안에 있는 것을 전부** 끌어다 놓은 뒤 Commit 합니다.
   올린 목록에 `.github` 가 있는지 꼭 확인하세요. 이 폴더가 자동 반영을 담당합니다.
3. Settings > Pages > Source 를 **GitHub Actions** 로 바꿉니다.
4. Actions 탭 > Update and publish site > Run workflow 를 누릅니다.
   (2번 직후 자동 실행이 빨간색으로 실패해 있어도 정상입니다. 3번 전이라 그렇습니다)
5. 초록색 체크가 뜨면 `https://내아이디.github.io/korean-drinks/` 가 열립니다. 주소는 사이트 안에 자동으로 들어갑니다.

이 주소를 인스타 프로필, 유튜브 채널 링크, 영상 설명란에 넣으세요.

## 그다음부터 자동으로 되는 일
- 30분마다 유튜브 채널을 확인해 새 영상을 올립니다. GitHub 사정에 따라 조금 늦을 수 있습니다.
- 제목이나 설명에 음료 이름이 있으면 그 음료 페이지에도 들어갑니다.
- 유튜브에서 지운 최근 영상은 사이트에서도 빠집니다.
- 유튜브 설명에 `KR: 한글 제목`, `JP: 일본어 제목`, `CN: 중국어 간체 제목`, `TW: 번체 제목` 줄이 있으면 각 언어 페이지에 그 제목이 나옵니다. 없으면 영어 제목이 나옵니다.

## 직접 바꿀 때 (github-upload 안의 파일)
| 바꿀 것 | 파일 |
|---|---|
| 문의 이메일, 계정 이름 | `data/site.json` (email 이 비어 있으면 화면에 안 나옴) |
| 새 음료 메일 알림 | `data/site.json` 의 `kit_form` 에 Kit 폼 번호를 넣으면 신청 칸과 개인정보 안내 페이지가 나타남 (비우면 사라짐). 문구는 `data/signup.json` |
| 방문자 통계 | `data/site.json` 의 `goatcounter` (통계는 sippyhamster.goatcounter.com 에 로그인해서 봄. 비우면 꺼짐) |
| 구글 검색 등록 | `data/site.json` 의 `google_verify` (지우면 구글 서치 콘솔 등록이 풀림) |
| 음료 설명 | `data/drinks/` 의 음료별 파일 |
| 술 코너 | 술별 설명은 `data/sul/` (`group` 은 빚은 술 `brew`, 소주와 내린 술 `distil`, 과일·인삼 술 `fruit`. `region` 은 `seoul` `gangwon` `chungcheong` `jeolla` `gyeongsang` `jeju` `all`. 술이 아닌 재료 사진이면 `photo_kind` 를 `ing`, 만드는 모습이면 `make`), 코너 문구와 나이 확인 창은 `data/sul_ui.json`. 첫 화면, 주문하기, 소개 영상에는 나오지 않음 |
| 집에서 만드는 법 | 음료 파일 안의 `recipe` (있으면 페이지에 나타남) |
| 가 볼 찻집과 양조장 | `data/places.json` (`drinks` 는 나올 페이지의 음료 id, `*sul` 은 모든 술). 문 닫은 곳은 지우기 |
| 링크를 보낼 때 뜨는 그림 | `assets/share/음료id.jpg` (1200x630, `python3 tools/share.py` 로 다시 만듦. 없으면 공통 그림) |
| 만드는 과정 영상 | `data/craft.json`. 다른 채널의 영상이라 지워지면 화면이 비니, 영상 번호(`yt`)와 채널 이름, 길이를 바꿔 주면 됨 |
| 일본어·중국어 화면 문구 | `data/ui_more.json` |
| 영상 제목과 음료 분류 | `data/videos.json` |
| 주문하기 음성 | `assets/voice/음료id-잔수.mp3` (한 잔, 두 잔, 세 잔). 음료를 추가하면 음성 3개도 추가. 음료 파일에 `"bowl": true` 를 넣으면 그릇으로 셈 |
| 퀴즈 문제와 문구 | 식혜 `data/quiz.json`, 오미자 `data/quiz-omija.json`, 수정과 `data/quiz-sujeonggwa.json` (`ok` 는 정답 번호, 0부터 셈. 틀리면 정답을 보여 준 뒤 다음 문제로 넘어감) |
| 음료 사진 | `assets/photos/` 의 같은 이름 파일(720~900px)과 `assets/photos/s/` 의 작은 파일(240px). 바꾸면 둘 다 바꾸고 음료 파일의 photo 출처도 수정 |
| 전통 배경과 전통 사진 칸 | 사진은 `assets/tradition/`, 글과 출처는 `data/tradition.json` |
| 첫 화면 소개 영상 | `assets/intro.mp4`, 멈춘 화면은 `assets/intro.jpg`, 사진과 음악 출처는 `data/intro.json` |

새 음료는 `data/drinks/` 에 파일 하나, `assets/photos/` 에 정사각형 사진 하나를 더하면 카드, 페이지, 비교표, 주문 문장에 모두 추가됩니다.

GitHub에서 파일을 고치면 사이트가 자동으로 다시 만들어집니다. 예약 실행은 저장소에 60일간 변화가 없으면 멈출 수 있으니, 그때는 Actions 탭에서 다시 켜세요.

## 따로 번역해 둔 8개 언어

인도네시아어(id), 힌디어(hi), 스페인어(es), 필리핀어(tl), 말레이어(ms), 베트남어(vi), 벵골어(bn), 아랍어(ar)의 번역은 음료 파일이 아니라 `data/tr/언어.json` 에 "영어 문장 → 번역"으로 모아 두었습니다.
새 음료나 퀴즈를 넣을 때는 지금처럼 en, ko, ja, zh, zht 만 채우면 되고, 번역이 없는 문장은 영어로 보입니다.
`python3 build.py` 를 실행하면 번역이 빠진 문장을 알려 주니, 그 영어 문장을 해당 언어 파일의 `text` 에 그대로 넣고 번역을 적습니다. 영어 문장을 고치면 번역도 새 문장으로 다시 적어야 합니다.
술 코너는 en, ko, ja, zh, zht, id, hi 만 있습니다. 나머지 6개 언어(`build.py` 의 `NO_SUL`)에서 술 메뉴를 누르면 영어 술 코너로 갑니다. 아랍어는 오른쪽에서 왼쪽으로 읽습니다.
술 첫 화면 소개 영상은 `assets/sul-intro.mp4`, 그 사진 출처는 `data/sul_intro.json` 입니다.

## 댓글

방문자가 쓴 댓글은 구글 드라이브의 설문지 '홈페이지 댓글'에 모입니다. 바로 공개되지 않고, 읽어 본 뒤 `data/comments.json` 의 `list` 에 넣으면 보입니다. 스팸, 욕설, 광고, 전화번호나 이메일이 든 글은 올리지 않습니다.

```json
{"page": "makgeolli", "name": "Mia", "text": "Is it sweet?", "date": "2027-01-03", "reply": "Yes, a little!"}
```

새 댓글 확인과 답글은 Claude 예약 작업이 한 시간마다 `tools/comment.py` 로 합니다. `skip` 은 올리지 않기로 한 댓글의 번호입니다.

## 술 코너의 "구경만" 모드

술 규정이 엄격한 나라에서는 "술 이야기예요. 괜찮으신가요?" 안내 창이 먼저 뜨고, 주문하는 말, 파는 곳, 양조장이 직접 만든 영상이 빠지며, 상표가 보이는 사진은 흐린 사진(`assets/photos/look/`)으로 바뀝니다.

- 인도네시아어와 힌디어 페이지는 언제나 구경만 모드이고 검색에도 나오지 않게 했습니다 (`build.py` 의 `LOOK`)
- 다른 언어로 보더라도 기기 시간대가 `build.py` 의 `STRICT` 에 있는 나라면 구경만 모드로 바뀝니다. 나라를 넣고 빼려면 여기를 고치면 됩니다
- 안내 문구는 `data/sul_ui.json` 의 `look_` 으로 시작하는 칸
- 새 술 사진에 상표가 보이면 같은 이름의 흐린 사진을 `assets/photos/look/` (큰 사진)과 `assets/photos/look/s/` (240px)에 넣기
