"""Generate the single custom-page shell used by the admin page registry."""
from __future__ import annotations

from site_blocks import page, write


def main() -> None:
    body = """
    <article class="custom-article">
      <div class="container container--narrow">
        <nav class="crumbs" aria-label="Breadcrumb">
          <a href="index.html">Home</a><span>/</span><span data-custom-crumb>Studio page</span>
        </nav>
        <header class="custom-article__head">
          <div class="article-hero__meta">
            <span class="mono" data-custom-section>Studio</span>
            <span class="mono">Local preview</span>
            <span class="mono" data-custom-date></span>
          </div>
          <h1 data-custom-title>Page preview</h1>
          <p class="custom-article__summary" data-custom-summary></p>
        </header>
        <div class="article-body custom-article__body" data-custom-body>
          <p>This page is created from the Kuroki admin demo and stored in this browser. If you are seeing this message, the page record could not be found — open the admin panel to publish or edit it.</p>
        </div>
        <footer class="custom-article__foot">
          <p class="mono">Custom page · stored in localStorage · visible only in this browser</p>
          <a class="btn btn--ghost btn--small" href="admin.html">Edit in admin</a>
        </footer>
      </div>
    </article>
"""
    html_doc = page(
        "Custom page — Kuroki Tours",
        "A locally created Kuroki Tours page, managed from the studio admin demo and stored in this browser.",
        body,
        active="",
        og_image="assets/img/kanto-tokyo-1600.jpg",
        extra_script='  <script src="assets/js/custom.js"></script>',
        body_class="custom-page",
    )
    write("custom.html", html_doc)
    print("wrote custom.html")


if __name__ == "__main__":
    main()
