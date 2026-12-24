# 연말 인사 영상 (30초, 1080×1920)

완성본: `holiday-greeting.mp4`

다시 만들기 (ffmpeg, Python의 numpy, Node의 playwright 필요):

```
python3 music.py
node render.js
```

문구와 등장 시간은 `scene.html`의 `const T`에서 바꿉니다.
글꼴은 고운바탕(SIL OFL, `fonts/LICENSE`)이고, 배경음은 `music.py`로 합성했습니다.
