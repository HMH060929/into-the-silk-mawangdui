/* 上传 Cloudinary 后，只替换下面两项。相对路径以本文件所在项目为基准，
   首页与 html/realms、html/decode 子页共用，无 Windows 绝对路径。 */
(() => {
  'use strict';
  const root = new URL('../', document.currentScript.src);
  window.SILK_MEDIA = Object.freeze({
    openingVideo: new URL('assets/wheel/场景素材/9ea209536c9f7461095b42255736b1c7_raw.mp4', root).href,
    backgroundMusic: new URL('assets/wheel/场景素材/20261202_7254.mp3', root).href
  });
})();
