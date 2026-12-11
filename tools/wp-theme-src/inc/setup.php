<?php
if ( ! defined( 'ABSPATH' ) ) { exit; }

/** Create / update the pages of the site at the same URLs and hierarchy as the HTML version. */
function gl_setup( $replace = false ) {
	$list    = json_decode( file_get_contents( get_template_directory() . '/content/pages.json' ), true );
	$created = $updated = $kept = 0;
	$ids     = array();
	usort( $list, function ( $a, $b ) { return substr_count( $a['path'], '/' ) - substr_count( $b['path'], '/' ); } );
	foreach ( $list as $p ) {
		$content = file_get_contents( get_template_directory() . '/content/pages/' . $p['file'] );
		$parent  = isset( $ids[ $p['parent'] ] ) ? $ids[ $p['parent'] ] : 0;
		$path    = trim( $p['path'], '/' );
		$exist   = '' === $path ? null : get_page_by_path( $path, OBJECT, 'page' );
		if ( '' === $path ) { $exist = get_page_by_path( 'home', OBJECT, 'page' ); }
		$args = array(
			'post_type' => 'page', 'post_status' => 'publish', 'post_title' => $p['title'], 'post_name' => $p['slug'],
			'post_parent' => $parent, 'post_content' => wp_slash( $content ), 'menu_order' => (int) $p['order'],
		);
		if ( $exist ) {
			if ( $replace || 'publish' !== $exist->post_status ) {
				$args['ID'] = $exist->ID;
				wp_update_post( $args );
				$updated++;
			} else { $kept++; }
			$ids[ $p['path'] ] = $exist->ID;
		} else {
			$id = wp_insert_post( $args );
			if ( $id && ! is_wp_error( $id ) ) { $ids[ $p['path'] ] = $id; $created++; }
		}
	}
	if ( isset( $ids['/'] ) ) {
		update_option( 'show_on_front', 'page' );
		update_option( 'page_on_front', $ids['/'] );
	}
	update_option( 'blogname', 'Grey Label Forex Solution' );
	update_option( 'blogdescription', 'Grey label and white label forex technology provider' );
	update_option( 'permalink_structure', '/%postname%/' );
	flush_rewrite_rules();
	return array( 'created' => $created, 'updated' => $updated, 'kept' => $kept );
}

add_action( 'admin_menu', function () {
	add_theme_page( 'Theme Setup', 'Theme Setup', 'manage_options', 'gl-setup', 'gl_setup_page' );
} );

add_action( 'admin_post_gl_setup', function () {
	if ( ! current_user_can( 'manage_options' ) ) { wp_die( 'Not allowed.' ); }
	check_admin_referer( 'gl_setup' );
	$r = gl_setup( ! empty( $_POST['replace'] ) );
	wp_safe_redirect( add_query_arg( array( 'page' => 'gl-setup', 'c' => $r['created'], 'u' => $r['updated'], 'k' => $r['kept'] ), admin_url( 'themes.php' ) ) );
	exit;
} );

function gl_setup_page() {
	$n = count( json_decode( file_get_contents( get_template_directory() . '/content/pages.json' ), true ) );
	echo '<div class="wrap"><h1>Grey Label Forex Solution: Theme Setup</h1>';
	if ( isset( $_GET['c'] ) ) { // phpcs:ignore WordPress.Security.NonceVerification
		printf( '<div class="notice notice-success"><p>Done. Created %d, updated %d, kept %d. Home is the front page and permalinks use the post name.</p></div>', (int) $_GET['c'], (int) $_GET['u'], (int) $_GET['k'] ); // phpcs:ignore
	}
	printf( '<p>Creates the %d pages of the site at the same URLs and hierarchy as the HTML version, sets Home as the front page and switches permalinks to "Post name".</p>', (int) $n );
	echo '<form method="post" action="' . esc_url( admin_url( 'admin-post.php' ) ) . '"><input type="hidden" name="action" value="gl_setup">';
	wp_nonce_field( 'gl_setup' );
	echo '<p><label><input type="checkbox" name="replace" value="1"> Replace pages that already exist (their content is overwritten with the theme original)</label></p>';
	submit_button( 'Create / update pages' );
	echo '</form></div>';
}
