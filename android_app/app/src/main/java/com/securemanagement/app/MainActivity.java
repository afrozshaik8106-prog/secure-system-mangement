package com.securemanagement.app;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.GeolocationPermissions;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

public class MainActivity extends Activity {
    private WebView webView;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        webView = new WebView(this);
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setGeolocationEnabled(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                if (request.isForMainFrame()) {
                    view.loadDataWithBaseURL(null,
                        "<html><body style='background:#060b18;color:#e2e8f0;font-family:sans-serif;padding:24px'>" +
                        "<h2 style='color:#67e8f9'>Cannot connect to server</h2>" +
                        "<p>Make sure <b>secure_management.py</b> is running on port 8000.</p>" +
                        "<p><b>Emulator:</b> uses <code>http://10.0.2.2:8000/portal</code></p>" +
                        "<p><b>Real phone:</b> 10.0.2.2 only works on the Android Emulator. Use your PC's Wi-Fi IP instead.</p>" +
                        "<button onclick=\"location.href='http://10.2.9.52:8000/portal'\" style='padding:10px 18px;background:#0891b2;color:#fff;border:0;border-radius:8px;font-weight:bold'>Retry</button>" +
                        "</body></html>", "text/html", "UTF-8", null);
                }
            }
        });
        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onGeolocationPermissionsShowPrompt(String origin, GeolocationPermissions.Callback callback) {
                callback.invoke(origin, true, false);
            }
        });
        setContentView(webView);
        webView.loadUrl("http://10.2.9.52:8000/portal");
    }

    @Override
    public void onBackPressed() {
        if (webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }
}
