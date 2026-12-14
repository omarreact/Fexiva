<?php
/**
 * GreyLabelForexNet theme.
 *
 * The site looks exactly like the greylabelforex.net HTML site because it uses the same files: its stylesheets
 * (style.css, content.css, tailwind.css), fonts, images and scripts, and the same HTML markup, stored as one
 * Element block per HTML element (inc/element-block.php) so each element can be edited on its own. The theme
 * adds no CSS of its own, and WordPress's own front-end CSS is switched off so it cannot change the design.
 *
 * @package greylabelforex
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'FGL_VERSION', '2.0.0' );
define( 'FGL_DIR', get_template_directory() );

require FGL_DIR . '/inc/no-wp-css.php';
require FGL_DIR . '/inc/structure.php';
require FGL_DIR . '/inc/element-block.php';
require FGL_DIR . '/inc/forms.php';
require FGL_DIR . '/inc/seo.php';
require FGL_DIR . '/inc/setup.php';

add_action( 'after_setup_theme', function () {
	add_theme_support( 'title-tag' );
	add_theme_support( 'responsive-embeds' );
	add_theme_support( 'html5', array( 'search-form', 'gallery', 'caption', 'style', 'script' ) );
	// Block editor only: the HTML site's stylesheets, so Element blocks look like the site in the editor
	// (assets/editor/: copies of assets/css/ outside of CSS layers and with the site's positioning !important,
	// so that the editor's own styles do not win over them). Never loaded on the site.
	add_theme_support( 'editor-styles' );
	add_editor_style( array(
		'assets/editor/style.css',
		'assets/editor/content.css',
		'assets/editor/tailwind.css',
		'assets/editor/editor.css',
	) );
} );

/** Head of the HTML site: theme colour, icons and font preconnects. */
add_action( 'wp_head', function () {
	echo '<meta name="theme-color" content="#030a06">' . "\n";
	// A site icon chosen in Settings > General wins; otherwise the theme's brand icons.
	if ( ! has_site_icon() ) {
		echo '<link rel="icon" href="' . esc_url( get_theme_file_uri( 'assets/brand/favicon.ico' ) ) . '" sizes="any">' . "\n";
		echo '<link rel="icon" href="' . esc_url( get_theme_file_uri( 'assets/brand/icon-192.webp' ) ) . '" sizes="192x192" type="image/webp">' . "\n";
		echo '<link rel="apple-touch-icon" href="' . esc_url( get_theme_file_uri( 'assets/brand/icon-192.webp' ) ) . '" sizes="192x192">' . "\n";
	}
	echo '<script type="text/javascript">!function(o,c){var n=c.documentElement,t=" w-mod-";n.className+=t+"js",("ontouchstart"in o||o.DocumentTouch&&c instanceof DocumentTouch)&&(n.className+=t+"touch")}(window,document);</script>' . "\n";
	echo '<link rel="preload" href="' . esc_url( get_theme_file_uri( 'assets/fonts/switzer-regular.woff2' ) ) . '" as="font" type="font/woff2" crossorigin>' . "\n";
	echo '<link rel="preload" href="' . esc_url( get_theme_file_uri( 'assets/fonts/switzer-medium.woff2' ) ) . '" as="font" type="font/woff2" crossorigin>' . "\n";
}, 2 );

add_action( 'wp_enqueue_scripts', function () {
	wp_enqueue_style( 'fgl-style', get_theme_file_uri( 'assets/css/style.css' ), array(), FGL_VERSION );
	wp_enqueue_style( 'fgl-content', get_theme_file_uri( 'assets/css/content.css' ), array(), FGL_VERSION );
	wp_enqueue_style( 'fgl-tailwind', get_theme_file_uri( 'assets/css/tailwind.css' ), array(), FGL_VERSION );
	wp_enqueue_style( 'fgl-lenis', get_theme_file_uri( 'assets/vendor/lenis/lenis.css' ), array(), FGL_VERSION );
	// The HTML site's scripts, in its order (end of <body>, deferred). jQuery is the site's own copy (3.5.1), which
	// its Webflow bundle was built with.
	$fgl_footer = array( 'in_footer' => true, 'strategy' => 'defer' );
	wp_enqueue_script( 'fgl-jquery', get_theme_file_uri( 'assets/vendor/jquery/jquery-3.5.1.min.js' ), array(), FGL_VERSION, $fgl_footer );
	$fgl_webflow = ( is_front_page() || is_404() ) ? array( 'webflow.schunk.c42549641b7d4501.js', 'webflow.schunk.586efc6f9f297b85.js', 'webflow.schunk.61d0cf372c33aec0.js', 'webflow.7d442e23.ccd5fdfebe350c93.js' ) : array( 'webflow.schunk.586efc6f9f297b85.js', 'webflow.e89ed423.3ed4ba9a27cc5de8.js' );
	$fgl_prev    = 'fgl-jquery';
	foreach ( $fgl_webflow as $fgl_i => $fgl_file ) {
		wp_enqueue_script( 'fgl-webflow-' . $fgl_i, get_theme_file_uri( 'assets/js/' . $fgl_file ), array( $fgl_prev ), FGL_VERSION, $fgl_footer );
		$fgl_prev = 'fgl-webflow-' . $fgl_i;
	}
	wp_enqueue_script( 'fgl-gsap', get_theme_file_uri( 'assets/vendor/gsap/gsap.min.js' ), array( $fgl_prev ), FGL_VERSION, $fgl_footer );
	wp_enqueue_script( 'fgl-scrolltrigger', get_theme_file_uri( 'assets/vendor/gsap/ScrollTrigger.min.js' ), array( 'fgl-gsap' ), FGL_VERSION, $fgl_footer );
	wp_enqueue_script( 'fgl-splittext', get_theme_file_uri( 'assets/vendor/gsap/SplitText.min.js' ), array( 'fgl-scrolltrigger' ), FGL_VERSION, $fgl_footer );
	wp_enqueue_script( 'fgl-lenis', get_theme_file_uri( 'assets/vendor/lenis/lenis.min.js' ), array( 'fgl-splittext' ), FGL_VERSION, $fgl_footer );
	wp_enqueue_script( 'fgl-boot', get_theme_file_uri( 'assets/js/boot.js' ), array( 'fgl-lenis' ), FGL_VERSION, $fgl_footer );
	wp_enqueue_script( 'fgl-content', get_theme_file_uri( 'assets/js/content.js' ), array( 'fgl-boot', 'fgl-wp' ), FGL_VERSION, $fgl_footer );
	wp_enqueue_script( 'fgl-wp', get_theme_file_uri( 'assets/js/wp.js' ), array(), FGL_VERSION, array( 'in_footer' => true, 'strategy' => 'defer' ) );
	wp_localize_script( 'fgl-wp', 'fglWp', array(
		'home' => untrailingslashit( wp_make_link_relative( home_url( '/' ) ) ) . '/',
	) );
} );
