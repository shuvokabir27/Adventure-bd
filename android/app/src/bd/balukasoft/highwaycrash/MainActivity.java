package bd.balukasoft.highwaycrash;
import android.app.Activity; import android.graphics.Color; import android.media.AudioManager; import android.os.*; import android.view.*; import android.webkit.*;
import java.io.*; import java.util.*;
public class MainActivity extends Activity {
  static final String HOST = "game.highwaycrash.local"; WebView w;
  @Override protected void onCreate(Bundle b) {
    super.onCreate(b); Window win = getWindow(); win.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); setVolumeControlStream(AudioManager.STREAM_MUSIC);
    if (Build.VERSION.SDK_INT >= 28) { WindowManager.LayoutParams p = win.getAttributes(); p.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES; win.setAttributes(p); }
    w = new WebView(this); w.setBackgroundColor(Color.BLACK); w.setOverScrollMode(View.OVER_SCROLL_NEVER); setContentView(w); hide();
    WebSettings s = w.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setTextZoom(100);
    w.setWebChromeClient(new WebChromeClient());
    w.setWebViewClient(new WebViewClient() {
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
        if (!HOST.equals(r.getUrl().getHost())) return null; String p = r.getUrl().getPath(); p = p == null || p.equals("/") ? "index.html" : p.substring(1); Map<String, String> h = new HashMap<>(); h.put("Cache-Control", "no-cache");
        try { return new WebResourceResponse(type(p), p.endsWith("woff2") ? null : "utf-8", 200, "OK", h, getAssets().open(p)); } catch (IOException e) { return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", h, new ByteArrayInputStream(new byte[0])); }
      }
      @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !HOST.equals(r.getUrl().getHost()); }
      @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { recreate(); return true; }
    });
    w.loadUrl("https://" + HOST + "/");
  }
  static String type(String p) { return p.endsWith(".html") ? "text/html" : p.endsWith(".js") ? "text/javascript" : p.endsWith(".css") ? "text/css" : p.endsWith(".woff2") ? "font/woff2" : "application/octet-stream"; }
  void hide() {
    if (Build.VERSION.SDK_INT >= 30) { getWindow().setDecorFitsSystemWindows(false); WindowInsetsController c = getWindow().getInsetsController(); if (c != null) { c.hide(WindowInsets.Type.systemBars()); c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); } }
    else getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
  }
  @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) hide(); }
  @Override public void onBackPressed() { w.evaluateJavascript("window.__back?window.__back():false", r -> { if (!"true".equals(r)) finish(); }); }
  @Override protected void onPause() { super.onPause(); w.onPause(); }
  @Override protected void onResume() { super.onResume(); w.onResume(); }
  @Override protected void onDestroy() { w.destroy(); super.onDestroy(); }
}
