<?php
if ( ! defined( 'ABSPATH' ) ) { exit; }

/* ---------------------------------------------------------------- data */
function gl_pages() {
	static $list = null;
	if ( null === $list ) { $list = json_decode( file_get_contents( get_template_directory() . '/content/pages.json' ), true ); }
	return $list;
}

function gl_find_page( $path ) {
	$p = trim( $path, '/' );
	return get_page_by_path( '' === $p ? 'home' : $p, OBJECT, 'page' );
}

/**
 * Create / update the pages of the site at the same URLs and hierarchy as the HTML version.
 *
 * @param bool $replace Overwrite pages that already exist with the theme original.
 * @param bool $first   First run: also set the site title, tagline, front page and permalinks.
 */
function gl_setup( $replace = false, $first = true ) {
	$list    = gl_pages();
	$created = $updated = $kept = 0;
	$ids     = array();
	usort( $list, function ( $a, $b ) { return substr_count( $a['path'], '/' ) - substr_count( $b['path'], '/' ); } );
	foreach ( $list as $p ) {
		$content = file_get_contents( get_template_directory() . '/content/pages/' . $p['file'] );
		$parent  = isset( $ids[ $p['parent'] ] ) ? $ids[ $p['parent'] ] : 0;
		$exist   = gl_find_page( $p['path'] );
		$args    = array(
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
	if ( $first || $replace ) {
		gl_site_options( isset( $ids['/'] ) ? $ids['/'] : 0 );
	}
	update_option( 'gl_setup_done', time() );
	return array( 'created' => $created, 'updated' => $updated, 'kept' => $kept );
}

/** Front page, permalinks and (only while still default) the site title. */
function gl_site_options( $home_id = 0 ) {
	if ( ! $home_id ) {
		$h = gl_find_page( '/' );
		$home_id = $h ? $h->ID : 0;
	}
	if ( $home_id ) {
		update_option( 'show_on_front', 'page' );
		update_option( 'page_on_front', $home_id );
	}
	$name = (string) get_option( 'blogname' );
	if ( '' === $name || in_array( strtolower( $name ), array( 'wordpress', 'my wordpress website', 'my blog', 'my site', 'test', 'test site' ), true ) ) {
		update_option( 'blogname', 'GreyLabelForexNet' );
	}
	if ( '' === (string) get_option( 'blogdescription' ) || 'Just another WordPress site' === get_option( 'blogdescription' ) ) {
		update_option( 'blogdescription', 'Grey label and white label forex technology provider' );
	}
	update_option( 'permalink_structure', '/%postname%/' );
	flush_rewrite_rules();
}

/* ---------------------------------------------------------------- automatic setup on activation */
add_action( 'after_switch_theme', function () {
	if ( get_option( 'gl_setup_done' ) ) { return; }
	$r = gl_setup( false, true );
	set_transient( 'gl_setup_notice', $r, 300 );
} );

add_action( 'admin_notices', function () {
	$r = get_transient( 'gl_setup_notice' );
	if ( ! $r || ! current_user_can( 'manage_options' ) ) { return; }
	delete_transient( 'gl_setup_notice' );
	printf(
		'<div class="notice notice-success is-dismissible"><p><strong>GreyLabelForexNet is ready.</strong> %d pages created, Home set as the front page, permalinks set to Post name. <a href="%s">Open Theme Setup</a> &middot; <a href="%s" target="_blank" rel="noopener">View site</a></p></div>',
		(int) $r['created'], esc_url( admin_url( 'themes.php?page=gl-setup' ) ), esc_url( home_url( '/' ) )
	);
} );

/* ---------------------------------------------------------------- admin page */
add_action( 'admin_menu', function () {
	add_theme_page( 'Theme Setup', 'Theme Setup', 'manage_options', 'gl-setup', 'gl_setup_page' );
} );

add_action( 'admin_post_gl_setup', function () {
	if ( ! current_user_can( 'manage_options' ) ) { wp_die( 'Not allowed.' ); }
	check_admin_referer( 'gl_setup' );
	$mode = isset( $_POST['mode'] ) ? sanitize_key( wp_unslash( $_POST['mode'] ) ) : 'missing';
	if ( 'options' === $mode ) {
		gl_site_options();
		$q = array( 'page' => 'gl-setup', 'o' => 1 );
	} else {
		$r = gl_setup( 'replace' === $mode, 'replace' === $mode || ! get_option( 'gl_setup_done' ) );
		$q = array( 'page' => 'gl-setup', 'c' => $r['created'], 'u' => $r['updated'], 'k' => $r['kept'] );
	}
	wp_safe_redirect( add_query_arg( $q, admin_url( 'themes.php' ) ) );
	exit;
} );

function gl_setup_form( $mode, $label, $class = 'button', $confirm = '' ) {
	echo '<form method="post" action="' . esc_url( admin_url( 'admin-post.php' ) ) . '" style="display:inline-block;margin:0 .5rem .5rem 0"' . ( $confirm ? ' onsubmit="return confirm(\'' . esc_js( $confirm ) . '\')"' : '' ) . '>';
	echo '<input type="hidden" name="action" value="gl_setup"><input type="hidden" name="mode" value="' . esc_attr( $mode ) . '">';
	wp_nonce_field( 'gl_setup' );
	echo '<button type="submit" class="' . esc_attr( $class ) . '">' . esc_html( $label ) . '</button></form>';
}

function gl_setup_page() {
	$list    = gl_pages();
	$missing = 0;
	$rows    = '';
	foreach ( $list as $p ) {
		$ex = gl_find_page( $p['path'] );
		if ( ! $ex ) { $missing++; }
		$depth = substr_count( trim( $p['path'], '/' ), '/' );
		$rows .= sprintf(
			'<tr><td style="padding-left:%drem">%s</td><td><code>%s</code></td><td>%s</td><td>%s</td></tr>',
			1 + $depth * 1.2, esc_html( $p['title'] ), esc_html( $p['path'] ),
			$ex ? '<span style="color:#00a32a">&#10003; ' . esc_html( $ex->post_status ) . '</span>' : '<span style="color:#d63638">missing</span>',
			$ex ? '<a href="' . esc_url( get_edit_post_link( $ex->ID ) ) . '">Edit</a> &middot; <a href="' . esc_url( get_permalink( $ex->ID ) ) . '" target="_blank" rel="noopener">View</a>' : ''
		);
	}
	$front_ok = 'page' === get_option( 'show_on_front' ) && gl_find_page( '/' ) && (int) get_option( 'page_on_front' ) === gl_find_page( '/' )->ID;
	$perma_ok = '/%postname%/' === get_option( 'permalink_structure' );
	$php_ok   = version_compare( PHP_VERSION, '7.4', '>=' );
	$wp_ok    = version_compare( get_bloginfo( 'version' ), '6.4', '>=' );
	$mark     = function ( $ok ) { return $ok ? '<span style="color:#00a32a">&#10003;</span>' : '<span style="color:#d63638">&#10007;</span>'; };

	echo '<div class="wrap"><h1>GreyLabelForexNet: Theme Setup</h1>';
	if ( isset( $_GET['c'] ) ) { // phpcs:ignore WordPress.Security.NonceVerification
		printf( '<div class="notice notice-success"><p>Done. Created %d, updated %d, kept %d.</p></div>', (int) $_GET['c'], (int) $_GET['u'], (int) $_GET['k'] ); // phpcs:ignore
	}
	if ( isset( $_GET['o'] ) ) { // phpcs:ignore WordPress.Security.NonceVerification
		echo '<div class="notice notice-success"><p>Front page and permalinks have been reset.</p></div>';
	}
	echo '<h2>Status</h2><table class="widefat striped" style="max-width:640px"><tbody>';
	printf( '<tr><td>%s</td><td>Pages created</td><td>%d of %d</td></tr>', $mark( 0 === $missing ), count( $list ) - $missing, count( $list ) );
	printf( '<tr><td>%s</td><td>Home is the front page</td><td></td></tr>', $mark( $front_ok ) );
	printf( '<tr><td>%s</td><td>Permalinks use the post name</td><td><code>%s</code></td></tr>', $mark( $perma_ok ), esc_html( get_option( 'permalink_structure' ) ?: 'plain' ) );
	printf( '<tr><td>%s</td><td>PHP 7.4 or newer</td><td>%s</td></tr>', $mark( $php_ok ), esc_html( PHP_VERSION ) );
	printf( '<tr><td>%s</td><td>WordPress 6.4 or newer</td><td>%s</td></tr>', $mark( $wp_ok ), esc_html( get_bloginfo( 'version' ) ) );
	echo '</tbody></table>';

	echo '<h2>Actions</h2><p>';
	gl_setup_form( 'missing', $missing ? sprintf( 'Create %d missing pages', $missing ) : 'Check for missing pages', 'button button-primary' );
	gl_setup_form( 'options', 'Reset front page and permalinks' );
	gl_setup_form( 'replace', 'Restore every page from the theme', 'button', 'This overwrites the content of all 58 pages with the theme original. Continue?' );
	echo '</p><p class="description">Pages are created at the same URLs and hierarchy as the HTML version. &ldquo;Create&rdquo; never touches pages that already exist; &ldquo;Restore&rdquo; overwrites them with the original content.</p>';

	echo '<h2>Pages</h2><table class="widefat striped"><thead><tr><th>Page</th><th>URL</th><th>Status</th><th></th></tr></thead><tbody>' . $rows . '</tbody></table>'; // phpcs:ignore
	echo '<h2>Tips</h2><ul style="list-style:disc;margin-left:1.5rem"><li>Edit any page in the block editor: every element, heading, card and button is a block.</li><li>The header and footer are in <em>Appearance &gt; Editor &gt; Patterns &gt; Template parts</em>.</li><li>Forms are not connected to a mail service. Add your form plugin shortcode in place of the form block.</li><li>SEO titles, descriptions and schema come from the theme. Disable them if an SEO plugin is active.</li></ul></div>';
}

/* ---------------------------------------------------------------- WP-CLI: wp greylabel setup [--replace] */
if ( defined( 'WP_CLI' ) && WP_CLI ) {
	WP_CLI::add_command( 'greylabel setup', function ( $args, $assoc ) {
		$r = gl_setup( ! empty( $assoc['replace'] ), true );
		WP_CLI::success( sprintf( 'Created %d, updated %d, kept %d pages.', $r['created'], $r['updated'], $r['kept'] ) );
	}, array( 'shortdesc' => 'Create the GreyLabelForexNet pages and set the front page and permalinks.', 'synopsis' => array( array( 'type' => 'flag', 'name' => 'replace', 'optional' => true ) ) ) );
}
