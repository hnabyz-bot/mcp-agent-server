# 재현 가능한 배포 프로세스 가이드

**목적:** 한 번의 수정-검증-배포 사이클로 성공하는 재현 가능한 개발 프로세스 정립

**버전:** 1.0.0
**작성일:** 2026-01-29
**적용 대상:** forms-interface, 모든 정적 자원 배포

---

## 1. 핵심 원칙

### 1.1 실패에서 학습한 원칙

**과거 실패 사례:**
- 반복되는 Git 권한 오류 (www-data:www-data로 chown → git pull 불가)
- UTF-8 인코딩 깨짐 (한글 텍스트가 `?`로 표시)
- Cloudflare Tunnel 경로 불일치 (외부 접속 시 구버전 표시)
- Nginx 설정 중복 및 오류

**도출된 원칙:**
1. **영구적 솔루션:** 일회성 수정이 아닌 시스템적 해결
2. **자동화 검증:** 사람이 아닌 스크립트가 검증
3. **인코딩 보존:** Git을 통한 직접 복사로 파일 변환 방지
4. **다중 경로 고려:** 모든 접근 경로를 동시에 배포

### 1.2 성공을 위한 필수 조건

✅ **UTF-8 인코딩 보존 시스템**
- `.gitattributes`로 line ending 및 인코딩 강제
- 배포 스크립트에서 `git show HEAD:` 직접 복사
- 배포 전 `check-encoding.sh` 검증

✅ **파일 소유권 및 권한 정책**
- 사용자 소유권 유지 (raspi:raspi) → Git 작업 가능
- 웹 서비스를 위한 최소 권한만 부여 (755/644)
- Cloudflare Tunnel 경로만 별도 처리 (www-data:www-data)

✅ **자동화된 배포 파이프라인**
- 단일 스크립트로 모든 경로 동시 배포
- 배포 후 자동 검증
- 명확한 성공/실패 메시지

---

## 2. 사전 요구사항

### 2.1 Git 설정 확인

**.gitattributes 파일 존재 확인:**
```bash
cat .gitattributes
```

**필수 내용:**
```
* text=auto eol=lf
*.html text eol=lf
*.css text eol=lf
*.js text eol=lf
forms-interface/* text diff=utf-8
```

**파일이 없으면 생성:**
```bash
cat > .gitattributes << 'EOF'
# Git Encoding and Line Ending Configuration
* text=auto eol=lf
*.html text eol=lf
*.css text eol=lf
*.js text eol=lf
forms-interface/* text diff=utf-8
EOF
```

### 2.2 배포 스크립트 검증

**deploy-forms.sh 핵심 로직 확인:**
```bash
# 1. UTF-8 보존 복사
git show HEAD:forms-interface/index.html | sudo tee "$CLOUDFLARE_FORMS_PATH/index.html" > /dev/null

# 2. 소유권 정책 (사용자 유지)
sudo find "$FORMS_DIR" -type d -exec chmod 755 {} \;
sudo find "$FORMS_DIR" -type f -exec chmod 644 {} \;

# 3. 다중 경로 배포
# - 심볼릭 링크: /var/www/html/forms
# - Cloudflare: /var/www/forms.abyz-lab.work
```

### 2.3 검증 스크립트 준비

**UTF-8 검증 스크립트 존재 확인:**
```bash
ls -l scripts/check-encoding.sh
```

**실행 권한 확인:**
```bash
chmod +x scripts/check-encoding.sh
```

---

## 3. 표준 개발 워크플로우

### 3.1 수정 단계 (Windows)

**1. 기능 브랜치 사용:**
```bash
git checkout -b feature/your-feature-name
# 또는 기존 브랜치
git checkout n8n-forms
```

**2. 파일 수정:**
- VSCode 또는 UTF-8 지원 에디터 사용
- 파일 인코딩: UTF-8 without BOM 확인
- Line ending: LF 확인

**3. 로컬 검증 (선택사항):**
```bash
# Python 간이 서버로 로컬 확인
cd forms-interface
python -m http.server 8000
# 브라우저에서 http://localhost:8000 확인
```

**4. 커밋 및 푸시:**
```bash
git add forms-interface/
git commit -m "feat: Description of changes"
git push origin n8n-forms
```

### 3.2 배포 단계 (Raspberry Pi)

**1. 최신 코드 가져오기:**
```bash
cd ~/workspace/mcp-agent-server
git pull origin n8n-forms
```

**2. UTF-8 인코딩 검증 (선택사항이지만 권장):**
```bash
./scripts/check-encoding.sh
```

**3. 배포 실행:**
```bash
./deploy-forms.sh
```

**4. 성공 메시지 확인:**
```
✓ Cloudflare Tunnel deployment updated
✓ Deployment verification completed
===================================
Deployment completed successfully!
===================================
```

### 3.3 검증 단계

**1. 외부 접속 확인:**
- 브라우저에서 https://forms.abyz-lab.work 접속
- 변경사항 반영 확인
- 개발자 도구(F12)로 캐시 삭제 후 새로고침

**2. 한글 텍스트 확인:**
- 모든 한글이 정상적으로 표시되는지 확인
- `?` 문자가 없는지 확인

**3. 기능 테스트:**
- 폼 입력 및 제출 테스트
- 파일 업로드 테스트
- 유효성 검사 테스트

---

## 4. 문제 해결 가이드

### 4.1 Git 권한 오류

**증상:**
```
error: unable to unlink old 'forms-interface/README.md': Permission denied
```

**원인:**
- 파일 소유권이 www-data:www-data로 변경됨
- 사용자(raspi)가 파일을 수정할 수 없음

**해결:**
```bash
# 소유권 복원
sudo chown -R raspi:raspi forms-interface/

# 권한 복원
sudo find forms-interface/ -type d -exec chmod 755 {} \;
sudo find forms-interface/ -type f -exec chmod 644 {} \;
```

**예방:**
- deploy-forms.sh에서 `chown www-data:www-data` 사용하지 않기
- 사용자 소유권 유지 (raspi:raspi)

### 4.2 UTF-8 인코딩 깨짐

**증상:**
```
<title>?슈 ?출 | Issue Submission</title>
```

**원인:**
- Windows에서 UTF-8 BOM 또는 잘못된 인코딩으로 저장
- `cp` 명령어로 복사 시 인코딩 변환

**해결:**
```bash
# 방법 1: Git에서 직접 복사
git show HEAD:forms-interface/index.html | sudo tee /var/www/forms.abyz-lab.work/index.html > /dev/null

# 방법 2: iconv로 변환
iconv -f CP949 -t UTF-8 index.html > index.html.utf8
mv index.html.utf8 index.html
```

**예방:**
- VSCode 설정: `"files.encoding": "utf8"` (BOM 없음)
- .gitattributes로 Git 인코딩 규칙 강제
- 배포 전 check-encoding.sh 실행

### 4.3 외부 접속 시 구버전 표시

**증상:**
- 로컬 확인 시 정상
- https://forms.abyz-lab.work 접속 시 구버전

**원인:**
- Cloudflare Tunnel이 다른 경로를 서빙
- 배포가 하나의 경로에만 적용됨

**해결:**
```bash
# 두 경로 모두 확인
ls -l /var/www/html/forms/
ls -l /var/www/forms.abyz-lab.work/

# Cloudflare Tunnel 경로에 직접 복사
git show HEAD:forms-interface/index.html | sudo tee /var/www/forms.abyz-lab.work/index.html > /dev/null
```

**예방:**
- deploy-forms.sh에서 두 경로 모두 자동 배포
- 배포 후 두 경로 모두 검증

### 4.4 배포 스크립트 문법 오류

**증상:**
```
./deploy-forms.sh: line 170: syntax error near unexpected token `fi'
```

**원인:**
- 중복된 `fi` 또는 `done` 키워드
- if/for 루프 구조 불일치

**해결:**
```bash
# 문법 검증
bash -n deploy-forms.sh

# ShellCheck 설치 및 실행 (권장)
sudo apt install shellcheck
shellcheck deploy-forms.sh
```

**예방:**
- 에디터에서 Bash 문법 하이라이팅 사용
- 커밋 전 `bash -n`으로 검증

---

## 5. 체크리스트

### 5.1 배포 전 체크리스트

**Git 설정:**
- [ ] `.gitattributes` 파일 존재 및 올바른 설정
- [ ] 기능 브랜치 사용 중 (main이 아님)

**파일 상태:**
- [ ] 수정된 파일 UTF-8 인코딩 확인
- [ ] Line ending: LF (CRLF 아님)
- [ ] 불필요한 파일 없음 (node_modules 등)

**배포 스크립트:**
- [ ] `deploy-forms.sh` 실행 권한 있음
- [ ] 문법 검증 통과 (`bash -n deploy-forms.sh`)
- [ ] UTF-8 검증 스크립트 존재

### 5.2 배포 후 체크리스트

**배포 성공:**
- [ ] "Deployment completed successfully!" 메시지
- [ ] Cloudflare Tunnel 파일 업데이트 확인

**외부 접속:**
- [ ] https://forms.abyz-lab.work 접속 가능
- [ ] 한글 텍스트 정상 표시
- [ ] 변경사항 반영됨

**기능:**
- [ ] 폼 제출 정상 작동
- [ ] 파일 업로드 작동
- [ ] 유효성 검사 작동

### 5.3 롤백 절차

문제 발생 시 즉시 롤백:

```bash
# 1. 이전 커밋 확인
git log --oneline -10

# 2. 롤백
git reset --hard <previous-commit-hash>
git push origin n8n-forms --force

# 3. 라즈베리 파이에서
cd ~/workspace/mcp-agent-server
git pull origin n8n-forms
./deploy-forms.sh
```

---

## 6. 모범 사례

### 6.1 커밋 메시지 규칙

**형식:**
```
<type>: <description>

[optional body]

[optional footer]
```

**Type:**
- `feat`: 새로운 기능
- `fix`: 버그 수정
- `docs`: 문서만 변경
- `refactor`: 코드 리팩토링
- `test`: 테스트 추가/수정
- `chore`: 빌드/설정 변경

**예시:**
```
feat: Place Labels and Related Issues fields on same row

- Modified layout to display Labels and Related Issues side by side
- Uses form-row class for horizontal alignment
- Improves form compactness and visual organization
```

### 6.2 브랜치 전략

**기능 브랜치:**
- `feature/feature-name`: 새로운 기능
- `fix/bug-name`: 버그 수정
- `hotfix/urgent-fix`: 긴급 수정

**메인 브랜치:**
- `main`: 프로덕션 (안정)
- `develop`: 개발 통합

**워크플로우:**
```
1. feature/xxx 브랜치 생성
2. 개발 및 커밋
3. develop으로 Pull Request
4. 코드 리뷰
5. 머지
6. develop → main 배포
```

### 6.3 검증 자동화

**Pre-commit Hook (선택사항):**
```bash
# .git/hooks/pre-commit
#!/bin/bash
./scripts/check-encoding.sh
if [ $? -ne 0 ]; then
    echo "UTF-8 encoding check failed. Commit aborted."
    exit 1
fi
```

**설치:**
```bash
cp .git/hooks/pre-commit.sample .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

---

## 7. 참고 자료

### 7.1 관련 문서

- [DEPLOYMENT_GUIDE.md](../DEPLOYMENT_GUIDE.md) - 전체 배포 가이드
- [check-encoding.sh](../scripts/check-encoding.sh) - UTF-8 검증 스크립트
- [deploy-forms.sh](../deploy-forms.sh) - 자동화 배포 스크립트

### 7.2 외부 참고

- [Git Attributes 문서](https://git-scm.com/docs/gitattributes)
- [UTF-8 인코딩 가이드](https://www.utf8.com/)
- [ShellCheck](https://www.shellcheck.net/) - Bash 스크립트 린터

---

## 8. 변경 이력

| 버전 | 날짜 | 변경 사항 | 작성자 |
|------|------|-----------|--------|
| 1.0.0 | 2026-01-29 | 초기 버전, 성공 사례 문서화 | Alfred |

---

**문의사항:** 개발팀에 문의하거나 [GitHub Issues](https://github.com/hnabyz-bot/mcp-agent-server/issues)를 이용하세요.
