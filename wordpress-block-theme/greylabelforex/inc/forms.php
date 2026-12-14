<?php
/**
 * Sends the quote, contact and newsletter forms by email.
 *
 * The forms keep the HTML site's markup and its validation in app.js. assets/js/wp.js sends the fields here
 * and they are emailed with wp_mail() to the site admin email (change it with the "fgl_form_recipient" filter).
 *
 * @package greylabelforex
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

function fgl_send_form() {
	check_ajax_referer( 'fgl_form', 'nonce' );
	// phpcs:disable WordPress.Security.NonceVerification.Missing -- checked above.
	$form   = isset( $_POST['fgl_form'] ) ? sanitize_key( wp_unslash( $_POST['fgl_form'] ) ) : 'form';
	$page   = isset( $_POST['fgl_page'] ) ? esc_url_raw( wp_unslash( $_POST['fgl_page'] ) ) : '';
	$fields = isset( $_POST['fields'] ) && is_array( $_POST['fields'] ) ? wp_unslash( $_POST['fields'] ) : array(); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized -- sanitized below.
	// phpcs:enable

	$lines = array();
	$email = '';
	foreach ( $fields as $name => $value ) {
		$name  = sanitize_key( $name );
		$value = is_array( $value ) ? implode( ', ', array_map( 'sanitize_text_field', $value ) ) : sanitize_textarea_field( $value );
		if ( '' === $name || '' === $value || 'consent' === $name ) {
			continue;
		}
		if ( 'email' === $name ) {
			$email = sanitize_email( $value );
		}
		$lines[] = ucwords( str_replace( '_', ' ', $name ) ) . ': ' . $value;
	}
	if ( ! $lines ) {
		wp_send_json_error( array( 'message' => 'empty' ), 400 );
	}
	if ( $page ) {
		$lines[] = '';
		$lines[] = 'Sent from: ' . $page;
	}

	$to      = apply_filters( 'fgl_form_recipient', get_option( 'admin_email' ), $form );
	$subject = sprintf( '[%s] %s', wp_specialchars_decode( get_bloginfo( 'name' ), ENT_QUOTES ), ucwords( str_replace( array( '-', '_' ), ' ', $form ) ) );
	$headers = is_email( $email ) ? array( 'Reply-To: ' . $email ) : array();

	if ( wp_mail( $to, $subject, implode( "\n", $lines ), $headers ) ) {
		wp_send_json_success();
	}
	wp_send_json_error( array( 'message' => 'mail' ), 500 );
}
add_action( 'wp_ajax_fgl_send_form', 'fgl_send_form' );
add_action( 'wp_ajax_nopriv_fgl_send_form', 'fgl_send_form' );
