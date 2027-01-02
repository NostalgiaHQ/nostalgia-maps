// A thread with 16 MB of stack.
#pragma once
#include <pthread.h>
#include <cstdlib>
struct big_thread
{
	pthread_t t{}; bool on = false;
	struct job { void ( *f )( int ); int i; };
	big_thread() = default;
	template<typename F> big_thread( F f, int i ) {
		pthread_attr_t a; pthread_attr_init( &a ); pthread_attr_setstacksize( &a, 16 << 20 );
		on = !pthread_create( &t, &a, []( void *p ) -> void * { job j = *(job *)p; delete (job *)p; j.f( j.i ); return nullptr; }, new job{ f, i } );
		if ( !on ) abort();
		pthread_attr_destroy( &a );
	}
	void join() { pthread_join( t, nullptr ); on = false; }
	bool joinable() const { return on; }
};
